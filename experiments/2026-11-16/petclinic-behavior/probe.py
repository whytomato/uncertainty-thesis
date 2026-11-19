from runtime import *
import traceback
if __name__=='__main__':
    dest=ROOT/'evidence'/('probe-'+time.strftime('%Y%m%d-%H%M%S'))
    rt=Runtime(dest)
    results=[]
    try:
        rt.start()
        def req(m,p,b=None):
            x=http(m,BASE+p,b);results.append(x);print(m,p,x['status'],str(x['response'])[:500],flush=True);return x['response']
        missing=1000000000
        req('GET',f'/api/customer/owners/{missing}')
        req('GET',f'/api/gateway/owners/{missing}')
        req('GET',f'/api/customer/owners/{missing}/pets/{missing}')
        req('POST',f'/api/visit/owners/{missing}/pets/{missing}/visits',{'date':'2026-11-16','description':'ModelProbe'})
        req('GET',f'/api/visit/owners/{missing}/pets/{missing}/visits')
        o=req('POST','/api/customer/owners',{'firstName':'ModelProbe','lastName':'Research','address':'1 Test Road','city':'Testville','telephone':'1234567890'})
        p=req('POST',f"/api/customer/owners/{o['id']}/pets",{'name':'ModelPet','birthDate':'2024-01-01','typeId':2})
        req('POST',f"/api/visit/owners/{o['id']}/pets/{p['id']}/visits",{'date':'2026-11-16','description':'ModelProbe'})
        req('GET',f"/api/gateway/owners/{o['id']}")
    except BaseException:
        (dest/'failure.txt').write_text(traceback.format_exc());raise
    finally:
        (dest/'events.json').write_text(json.dumps(results,indent=2));rt.close()
