"""Real Travel create/update/cancel readbacks; synthetic passenger, local repositories."""
from pathlib import Path
import sys,uuid,urllib.parse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from http_evidence import Evidence
def main():
 e=Evidence(Path(__file__).resolve().parents[1]/'evidence/travel/events.json')
 person=dict(firstName='Research',lastName='Travel',dateOfBirth='1990-01-01',passportNumber='TEST-ONLY',email='research-'+uuid.uuid4().hex[:8]+'@example.com',phoneNumber='0000000000')
 for domain,port in [('cars',41200),('hotels',41300),('flights',41400)]:
  base=f'http://127.0.0.1:{port}/api/v1';s,catalog=e.request('GET',base+'/'+domain);assert s==200 and catalog
  item=catalog[0]
  if domain=='cars':
   driver=person.copy();driver['driverLicenseNumber']=driver.pop('passportNumber')
   create=dict(locationId=item['locationId'],carId=item['carId'],drivers=[driver],pickUpDate='2027-06-01',returnDate='2027-06-03');update=dict(drivers=[driver],pickUpDate='2027-06-02',returnDate='2027-06-04');field='pickUpDate'
  elif domain=='hotels':
   s,rooms=e.request('GET',base+'/hotels/'+item['hotelId']+'/rooms');assert s==200 and rooms
   create=dict(hotelId=item['hotelId'],roomId=rooms[0]['roomId'],guests=[person],checkInDate='2027-06-01',checkOutDate='2027-06-03');update=dict(guests=[person],checkInDate='2027-06-02',checkOutDate='2027-06-04');field='checkInDate'
  else:
   create=dict(passengers=[person],flightNumbers=[item['flightNumber']],travelDate='2027-06-01');update=dict(passengers=[person],flightNumbers=[item['flightNumber']],travelDate='2027-06-02');field='travelDate'
  s,created=e.request('POST',base+'/bookings',create);assert s in (200,201),created
  reference=created['bookingReference'];url=base+'/bookings/'+reference
  s,stored=e.request('GET',url);assert s==200 and stored[field]==create[field]
  s,changed=e.request('PUT',url,update);assert s==200,changed
  s,stored=e.request('GET',url);assert s==200 and stored[field]==update[field]
  s,cancelled=e.request('DELETE',url);assert s==200,cancelled
  s,stored=e.request('GET',url);assert s==200 and stored['status']=='CANCELLED',stored
  e.verified('travel_'+domain+'_create_update_cancel',bookingReference=reference,status=stored['status'])
 print('Three real Travel booking lifecycles passed')
if __name__=='__main__':main()
