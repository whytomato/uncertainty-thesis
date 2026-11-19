"""Compare upstream fixed revisions over actual HTTP and HSQLDB state."""
import unittest, pathlib, subprocess
from live_support import Lab,REPOS,JAVA
class VersionSmoke(unittest.TestCase):
    def test_upstream_pet_identifier_fix_and_remaining_owner_gap(self):
        lab=Lab('petclinic-versions');self.addCleanup(lab.close)
        lab.require_free_ports([38888,38081])
        jar=next((REPOS/'petclinic/spring-petclinic-config-server/target').glob('*.jar'))
        lab.start('version-config',[JAVA,'-Xmx192m','-jar',jar,'--server.port=38888','--server.address=127.0.0.1','--spring.profiles.active=native','--spring.cloud.config.server.native.search-locations=file:'+str(REPOS/'petclinic-config')+'/','--eureka.client.enabled=false'])
        lab.ready('http://127.0.0.1:38888/customers-service/default')
        for repo in ['petclinic','petclinic-current']:
            folder=REPOS/repo/'spring-petclinic-customers-service'
            sha=subprocess.check_output(['git','-C',str(REPOS/repo),'rev-parse','HEAD'],text=True).strip()
            expected='1d76b00d683e86b62867a6bf59530f8ab301244f' if repo=='petclinic' else 'e8b747ab522721076cacb5cf688eb8a54ba8c5c9'
            self.assertEqual(sha,expected)
            jar=next((folder/'target').glob('*.jar'))
            lab.start('version-customers',[JAVA,'-Xmx256m','-jar',jar,'--server.port=38081','--server.address=127.0.0.1','--eureka.client.enabled=false','--management.tracing.enabled=false'],cwd=folder,env={'CONFIG_SERVER_URL':'http://127.0.0.1:38888/'})
            lab.ready('http://127.0.0.1:38081/actuator/health')
            b='http://127.0.0.1:38081'
            status,owner=lab.request('POST',b+'/owners',{'firstName':'Version','lastName':'Smoke','address':'1 Test Road','city':'Testville','telephone':'1234567890'})
            self.assertEqual(status,201)
            pets=[]
            for name in ['PathTarget','BodyTarget']:
                status,pet=lab.request('POST',b+f"/owners/{owner['id']}/pets",{'id':0,'name':name,'birthDate':'2020-01-01','typeId':2})
                self.assertEqual(status,201);pets.append(pet)
            a,z=pets
            status,_=lab.request('PUT',b+f"/owners/{owner['id']}/pets/{a['id']}",{'id':z['id'],'name':'Changed','birthDate':'2020-01-01','typeId':2})
            self.assertEqual(status,204)
            _,aa=lab.request('GET',b+f"/owners/{owner['id']}/pets/{a['id']}")
            _,zz=lab.request('GET',b+f"/owners/{owner['id']}/pets/{z['id']}")
            self.assertEqual(aa['name'],'PathTarget' if repo=='petclinic' else 'Changed')
            self.assertEqual(zz['name'],'Changed' if repo=='petclinic' else 'BodyTarget')
            lab.record('version_observation',sha=sha,case='conflicting path and body pet IDs',path_pet=aa,body_pet=zz)
            # Upstream retains wildcard owner path even after correcting pet ID.
            status,_=lab.request('PUT',b+f"/owners/999999/pets/{a['id']}",{'id':a['id'],'name':'WrongOwnerPath','birthDate':'2020-01-01','typeId':2})
            self.assertEqual(status,204)
            _,aa=lab.request('GET',b+f"/owners/{owner['id']}/pets/{a['id']}")
            self.assertEqual(aa['name'],'WrongOwnerPath')
            lab.record('observed_defect',sha=sha,case='nonexistent owner ID in update path is not checked',pet=aa)
            lab.stop('version-customers')
if __name__=='__main__':unittest.main(verbosity=2)
