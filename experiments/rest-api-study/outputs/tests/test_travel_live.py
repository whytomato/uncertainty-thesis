"""Actual upstream Spring Boot processes + MCP Streamable HTTP. No LLM simulation.
Run after prepare_lab.py. All data is disposable upstream in-memory state.
Characterization assertions describe upstream defects, not desired behavior.
"""
import json, os, pathlib, unittest, urllib.request, urllib.error, time
from live_support import Lab, REPOS, ROOT

class Mcp:
    def __init__(self, lab, port):
        self.lab, self.url, self.session, self.seq = lab, f'http://127.0.0.1:{port}/mcp', None, 0
        response=self.rpc('initialize', {'protocolVersion':'2025-03-26','capabilities':{},'clientInfo':{'name':'research-smoke','version':'1.0'}})
        self.version=response['result']['protocolVersion']
        self.rpc('notifications/initialized', {}, notify=True)
    def rpc(self, method, params, notify=False):
        self.seq+=1
        body={'jsonrpc':'2.0','method':method,'params':params}
        if not notify: body['id']=self.seq
        headers={'Content-Type':'application/json','Accept':'application/json, text/event-stream'}
        if self.session: headers['Mcp-Session-Id']=self.session
        if hasattr(self,'version'): headers['MCP-Protocol-Version']=self.version
        req=urllib.request.Request(self.url,json.dumps(body).encode(),headers,method='POST')
        with urllib.request.urlopen(req,timeout=40) as r:
            self.session=r.headers.get('Mcp-Session-Id',self.session)
            if r.status==202: result={}
            elif 'text/event-stream' in r.headers.get('Content-Type',''):
                result=None
                for line in r:
                    if line.startswith(b'data:'):
                        message=json.loads(line[5:])
                        if message.get('id')==self.seq:
                            result=message;break
                if result is None: raise AssertionError('No matching MCP response')
            else: result=json.load(r)
        self.lab.record('mcp',url=self.url,request=body,response=result)
        return result
    def call(self,name,args): return self.rpc('tools/call',{'name':name,'arguments':args})

class TravelLive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.lab=Lab('travel');cls.addClassCleanup(cls.lab.close)
        cls.lab.require_free_ports([38100,38101,38200,38201,38300,38301])
        java=pathlib.Path(os.environ['RESEARCH_JAVA25_HOME'])/'bin/java' if 'RESEARCH_JAVA25_HOME' in os.environ else next((ROOT/'work/runtime').glob('jdk-25*/Contents/Home/bin/java'))
        cls.clients={};cls.bases={};cls.java=java
        for name,port in [('cars',38100),('flights',38200),('hotels',38300)]:
            cls.bases[name]=f'http://127.0.0.1:{port}'
            for suffix,ownport in [('microservice',port),('mcp-server',port+1)]:
                folder=REPOS/'travel'/name/f'{name}-{suffix}'
                jars=list((folder/'target').glob('*.jar'));assert len(jars)==1,jars
                cls.lab.start(f'travel-{name}-{suffix}',[java,'-Xmx256m','-jar',jars[0],f'--server.port={ownport}','--server.address=127.0.0.1'],cwd=folder,
                    env={f'{name.upper()}_API_BASE_URI':f'http://127.0.0.1:{port}'})
            cls.lab.ready(cls.bases[name]+'/actuator/health',90)
            # MCP server has no actuator dependency; establish protocol readiness.
            deadline=time.monotonic()+90
            while True:
                try:cls.clients[name]=Mcp(cls.lab,port+1);break
                except (OSError,TimeoutError):
                    if time.monotonic()>deadline:raise
                    time.sleep(1)
    def req(self,domain,method,path,body=None):return self.lab.request(method,self.bases[domain]+path,body)
    def test_01_three_mcp_catalogs(self):
        for domain,client in self.clients.items():
            data=client.rpc('tools/list',{})
            self.assertGreaterEqual(len(data['result']['tools']),5)
            self.lab.record('assertion_passed',case=f'{domain} actual MCP initialize and tools/list',tool_count=len(data['result']['tools']))
    def test_02_three_domain_mcp_write_read_cancel(self):
        person={'firstName':'Smoke','lastName':'Research','dateOfBirth':'1990-01-15','passportNumber':'TEST123','email':'smoke@example.com','phoneNumber':'1234567890'}
        _,hotels=self.req('hotels','GET','/api/v1/hotels'); hotel=hotels[0]
        _,rooms=self.req('hotels','GET',f"/api/v1/hotels/{hotel['hotelId']}/rooms"); room=next(x for x in rooms if x['available'])
        _,cars=self.req('cars','GET','/api/v1/cars');car=next(x for x in cars if x['available'])
        _,flights=self.req('flights','GET','/api/v1/flights');flight=flights[0]
        driver={k:v for k,v in person.items() if k!='passportNumber'}|{'driverLicenseNumber':'TESTLICENSE'}
        cases=[('hotels','createHotelBooking','cancelHotelBooking',{'hotelId':hotel['hotelId'],'roomId':room['roomId'],'guests':[person],'checkInDate':'2027-01-10','checkOutDate':'2027-01-12'}),
          ('cars','createCarRentalBooking','cancelCarRentalBooking',{'locationId':car['locationId'],'carId':car['carId'],'drivers':[driver],'pickUpDate':'2027-01-10','returnDate':'2027-01-12'}),
          ('flights','createFlightBooking','cancelFlightBooking',{'passengers':[person],'flightNumbers':[flight['flightNumber']],'travelDate':'2027-01-10'})]
        for domain,create,cancel,body in cases:
            response=self.clients[domain].call(create,{'request':body})
            self.assertNotIn('error',response);self.assertFalse(response['result'].get('isError',False),response)
            _,bookings=self.req(domain,'GET','/api/v1/bookings')
            found=[b for b in bookings if b.get('guests',b.get('drivers',b.get('passengers',[])))[0]['firstName']=='Smoke' and b['status']=='CONFIRMED']
            self.assertEqual(len(found),1);booking=found[0]
            self.assertGreater(booking['totalPrice'],0)
            if domain=='hotels':
                _,inventory=self.req(domain,'GET',f"/api/v1/hotels/{hotel['hotelId']}/rooms")
                self.assertFalse(next(x for x in inventory if x['roomId']==room['roomId'])['available'])
            elif domain=='cars':
                _,inventory=self.req(domain,'GET','/api/v1/cars/'+car['carId']);self.assertFalse(inventory['available'])
            response=self.clients[domain].call(cancel,{'bookingReference':booking['bookingReference']})
            self.assertFalse(response['result'].get('isError',False),response)
            status,saved=self.req(domain,'GET','/api/v1/bookings/'+booking['bookingReference'])
            self.assertEqual(status,200);self.assertEqual(saved['status'],'CANCELLED')
            if domain=='hotels':
                _,inventory=self.req(domain,'GET',f"/api/v1/hotels/{hotel['hotelId']}/rooms")
                self.assertTrue(next(x for x in inventory if x['roomId']==room['roomId'])['available'])
            elif domain=='cars':
                _,inventory=self.req(domain,'GET','/api/v1/cars/'+car['carId']);self.assertTrue(inventory['available'])
            self.lab.record('assertion_passed',case=f'{domain} MCP -> REST create/read/cancel',booking=saved)
    def test_03_reverse_hotel_dates_are_confirmed(self):
        _,hotels=self.req('hotels','GET','/api/v1/hotels');hotel=hotels[0]
        _,rooms=self.req('hotels','GET',f"/api/v1/hotels/{hotel['hotelId']}/rooms");room=next(x for x in rooms if x['available'])
        body={'hotelId':hotel['hotelId'],'roomId':room['roomId'],'guests':[], 'checkInDate':'2027-02-10','checkOutDate':'2027-02-01'}
        status,booking=self.req('hotels','POST','/api/v1/bookings',body)
        self.assertEqual(status,201);self.assertEqual(booking['status'],'CONFIRMED');self.assertEqual(booking['totalPrice'],room['pricePerNight'])
        self.lab.record('observed_defect',case='reverse hotel dates and empty guests accepted; price clamped to one night',booking=booking)
        status,error=self.req('hotels','POST','/api/v1/bookings',body|{'checkInDate':'2027-04-01','checkOutDate':'2027-04-03'})
        self.assertEqual(status,500)
        self.lab.record('observed_limitation',case='single availability flag blocks even non-overlapping dates',response=error)
        self.req('hotels','DELETE','/api/v1/bookings/'+booking['bookingReference'])
    def test_04_empty_flight_booking_is_confirmed(self):
        status,booking=self.req('flights','POST','/api/v1/bookings',{'passengers':[],'flightNumbers':[],'travelDate':'2027-01-10'})
        self.assertEqual(status,201);self.assertEqual(booking['status'],'CONFIRMED');self.assertEqual(booking['totalPrice'],0)
        self.lab.record('observed_defect',case='empty flight and passenger arrays create zero-price confirmed booking',booking=booking)
    def test_05_reverse_car_dates_are_confirmed(self):
        _,cars=self.req('cars','GET','/api/v1/cars');car=next(x for x in cars if x['available'])
        status,booking=self.req('cars','POST','/api/v1/bookings',{'locationId':car['locationId'],'carId':car['carId'],'drivers':[],'pickUpDate':'2027-02-10','returnDate':'2027-02-01'})
        self.assertEqual(status,201);self.assertEqual(booking['totalPrice'],car['pricePerDay']);self.assertEqual(booking['status'],'CONFIRMED')
        self.lab.record('observed_defect',case='reverse rental dates and empty drivers accepted; price clamped to one day',booking=booking)
        self.req('cars','DELETE','/api/v1/bookings/'+booking['bookingReference'])

    def test_06_restart_loses_booking_state(self):
        status,before=self.req('flights','GET','/api/v1/bookings');self.assertEqual(status,200);self.assertGreater(len(before),0)
        refs={b['bookingReference'] for b in before}
        self.lab.stop('travel-flights-microservice')
        folder=REPOS/'travel/flights/flights-microservice';jar=next((folder/'target').glob('*.jar'))
        self.lab.start('travel-flights-microservice',[self.java,'-Xmx256m','-jar',jar,'--server.port=38200','--server.address=127.0.0.1'],cwd=folder)
        self.lab.ready(self.bases['flights']+'/actuator/health',90)
        _,after=self.req('flights','GET','/api/v1/bookings')
        self.assertFalse(refs & {b['bookingReference'] for b in after})
        self.lab.record('observed_limitation',case='actual flight process restart loses prior booking records',before_count=len(before),after_count=len(after))

if __name__=='__main__':unittest.main(verbosity=2)
