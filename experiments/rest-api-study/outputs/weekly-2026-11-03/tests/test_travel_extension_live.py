"""Real REST/MCP contract, concurrency and restart experiments. No model involved."""
import concurrent.futures,hashlib,json,os,pathlib,threading,time,unittest
from travel_support import Lab,ROOT,EVIDENCE
from mcp_support import Mcp
JAVA=pathlib.Path(os.environ['RESEARCH_JAVA25_HOME'])/'bin/java'
REPO=pathlib.Path(os.environ.get('TRAVEL_REPO',ROOT/'work/repos/travel'))
MODE=os.environ.get('TRAVEL_MODE','baseline')
PORT={'cars':39200,'hotels':39300,'flights':39400}
PERSON=dict(firstName='Weekly',lastName='Research',dateOfBirth='1990-01-15',passportNumber='SYNTHETIC',email='weekly@example.com',phoneNumber='1234567890')
class TravelExtension(unittest.TestCase):
 @classmethod
 def start_domain(cls,domain,suffix='microservice'):
  port=PORT[domain]+(suffix=='mcp-server');folder=REPO/domain/f'{domain}-{suffix}'
  jars=list((folder/'target').glob('*.jar'));assert len(jars)==1,jars
  cls.lab.start(f'{domain}-{suffix}',[JAVA,'-Xmx256m','-jar',jars[0],f'--server.port={port}','--server.address=127.0.0.1',
    '--management.endpoints.web.exposure.include=health,mappings','--spring.lifecycle.timeout-per-shutdown-phase=2s'],cwd=folder,
    env={domain.upper()+'_API_BASE_URI':f'http://127.0.0.1:{PORT[domain]}'})
  cls.lab.record('artifact',domain=domain,service=suffix,jar_sha256=hashlib.sha256(jars[0].read_bytes()).hexdigest())
  if suffix=='microservice':cls.lab.ready(f'http://127.0.0.1:{port}/actuator/health',120)
 @classmethod
 def setUpClass(cls):
  cls.lab=Lab('travel-extension');cls.addClassCleanup(cls.lab.close)
  cls.lab.require_free_ports([x+i for x in PORT.values() for i in [0,1]])
  cls.clients={}
  for d in PORT:
   cls.start_domain(d);cls.start_domain(d,'mcp-server')
   end=time.monotonic()+120
   while True:
    try:cls.clients[d]=Mcp(cls.lab,PORT[d]+1);break
    except OSError:
     if time.monotonic()>end:raise
     time.sleep(.5)
 def req(self,d,method,path,body=None):return self.lab.request(method,f'http://127.0.0.1:{PORT[d]}'+path,body)
 def test_01_shared_contract_runtime_inventory(self):
  mappings={}
  for d in PORT:
   status,data=self.req(d,'GET','/actuator/mappings');self.assertEqual(status,200);mappings[d]=data
   tools=self.clients[d].rpc('tools/list',{})['result']['tools'];self.assertTrue(tools)
   self.lab.record('catalog',domain=d,tools=tools)
  (EVIDENCE/'runtime-mappings.json').write_text(json.dumps(mappings,ensure_ascii=False,indent=2))
 def test_02_exclusive_resource_concurrent_booking(self):
  rounds=[]
  for d in ['cars','hotels']:
   _,items=self.req(d,'GET','/api/v1/'+d)
   if d=='hotels':
    hotel=items[0];_,items=self.req(d,'GET',f"/api/v1/hotels/{hotel['hotelId']}/rooms")
   assets=[x for x in items if x['available']][:5]
   self.assertEqual(len(assets),5)
   for asset in assets:
    if d=='cars':
     payload=dict(locationId=asset['locationId'],carId=asset['carId'],drivers=[{k:v for k,v in PERSON.items() if k!='passportNumber'}|{'driverLicenseNumber':'TESTLICENSE'}],pickUpDate='2027-03-01',returnDate='2027-03-03');key='carId'
    else:
     payload=dict(hotelId=asset['hotelId'],roomId=asset['roomId'],guests=[PERSON],checkInDate='2027-03-01',checkOutDate='2027-03-03');key='roomId'
    barrier=threading.Barrier(16)
    def send(_):barrier.wait(timeout=20);return self.req(d,'POST','/api/v1/bookings',payload)
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:responses=list(pool.map(send,range(16)))
    accepted=[x for status,x in responses if status==201]
    _,saved=self.req(d,'GET','/api/v1/bookings');confirmed=[x for x in saved if x[key]==asset[key] and x['status']=='CONFIRMED']
    self.assertGreaterEqual(len(accepted),1)
    self.assertEqual({x['bookingReference'] for x in accepted},{x['bookingReference'] for x in confirmed},'Returned success and repository state disagree')
    row=dict(domain=d,asset=asset[key],requests=16,statuses=[s for s,_ in responses],confirmed_refs=[x['bookingReference'] for x in confirmed])
    rounds.append(row);self.lab.record('concurrency_observation',**row)
    if MODE=='fixed':
     self.assertEqual(len(confirmed),1,'Exclusive asset double booked')
     self.assertEqual(sorted(row['statuses']),[201]+[409]*15)
    if len(confirmed)>1:
     self.req(d,'DELETE','/api/v1/bookings/'+confirmed[0]['bookingReference'])
     if d=='cars':_,current=self.req(d,'GET','/api/v1/cars/'+asset[key])
     else:
      _,rs=self.req(d,'GET',f"/api/v1/hotels/{asset['hotelId']}/rooms");current=next(r for r in rs if r[key]==asset[key])
     _,remaining=self.req(d,'GET','/api/v1/bookings');active=[x for x in remaining if x[key]==asset[key] and x['status']=='CONFIRMED']
     self.lab.record('partial_cancel_observation',domain=d,asset=asset[key],inventory_available=current['available'],remaining_confirmed=len(active))
    for b in confirmed:self.req(d,'DELETE','/api/v1/bookings/'+b['bookingReference'])
    if MODE=='fixed':
     status,rebooked=self.req(d,'POST','/api/v1/bookings',payload);self.assertEqual(status,201,rebooked)
     self.req(d,'DELETE','/api/v1/bookings/'+rebooked['bookingReference'])
  self.lab.record('verified',case='concurrency_characterization',mode=MODE,rounds=rounds,duplicate_rounds=sum(len(x['confirmed_refs'])>1 for x in rounds))
 def test_03_mcp_restart_separates_protocol_from_business_state(self):
  c=self.clients['flights'];_,flights=self.req('flights','GET','/api/v1/flights')
  payload=dict(passengers=[PERSON],flightNumbers=[flights[0]['flightNumber']],travelDate='2027-04-01')
  reply=c.call('createFlightBooking',{'request':payload});self.assertFalse(reply['result'].get('isError',False),reply)
  _,rows=self.req('flights','GET','/api/v1/bookings');matches=[b for b in rows if any(p['firstName']=='Weekly' for p in b['passengers'])]
  self.assertEqual(len(matches),1);ref=matches[0]['bookingReference']
  self.lab.stop('flights-microservice')
  failed=c.call('getFlightBooking',{'bookingReference':ref});self.assertEqual(failed.get('error',{}).get('message'),'text must not be null') if MODE=='baseline' else self.assertTrue(failed.get('result',{}).get('isError',False),failed)
  if MODE=='fixed':self.assertIn('java.nio.channels.ClosedChannelException',json.dumps(failed))
  self.start_domain('flights')
  status,body=self.req('flights','GET','/api/v1/bookings/'+ref);self.assertEqual(status,404)
  missing=c.call('getFlightBooking',{'bookingReference':ref});self.assertTrue(missing.get('result',{}).get('isError',False),missing)
  listed=c.call('getAllFlightsBookings',{});self.assertFalse(listed['result'].get('isError',False),listed)
  self.lab.record('verified',case='same_mcp_session_after_downstream_restart',booking_ref=ref,http_after_restart=status,
    transport_outage_result=failed,missing_booking_result=missing,list_result=listed)
if __name__=='__main__':unittest.main(verbosity=2)
