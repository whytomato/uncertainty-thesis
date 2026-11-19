"""Real central Agent -> MCP -> original flight service, then independent REST readback."""
import json,sys,uuid,urllib.parse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from http_evidence import Evidence
def main():
 e=Evidence(Path(__file__).resolve().parents[1]/'evidence/travel/agent-events.json')
 email='agent-'+uuid.uuid4().hex[:8]+'@example.com';conversation=str(uuid.uuid4())
 prompt=f'请为本地测试创建一张 AA100 航班的订单，日期 2027-07-10。乘客 Research Travel，生日 1990-01-01，护照 TEST-ONLY，邮箱 {email}，电话 0000000000。我已确认创建，请调用真实航班预订工具，只预订一次，并返回预订编号。'
 s,reply=e.request('GET','http://127.0.0.1:41500/api/v1/agent?'+urllib.parse.urlencode(dict(userInput=prompt,conversationId=conversation)),timeout=600)
 s2,bookings=e.request('GET','http://127.0.0.1:41400/api/v1/bookings')
 matches=[b for b in bookings if any(p['email']==email for p in b['passengers'])]
 assert s==200 and s2==200 and len(matches)==1,(s,reply,matches)
 b=matches[0];assert b['status']=='CONFIRMED' and b['travelDate']=='2027-07-10' and b['flightNumbers']==['AA100']
 assert b['bookingReference'] in reply
 e.verified('travel_central_agent_mcp_booking_readback',conversationId=conversation,bookingReference=b['bookingReference'],synthetic_email=email)
 print('Real central Agent booking verified:',b['bookingReference'])
if __name__=='__main__':main()
