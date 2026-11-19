import json, urllib.request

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

