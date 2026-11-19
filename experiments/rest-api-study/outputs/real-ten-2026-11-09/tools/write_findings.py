from pathlib import Path
import json
O=Path(__file__).resolve().parents[1]
def find_event(system,predicate):
 for p in sorted((O/'evidence'/system).glob('*/events.json')):
  for i,e in enumerate(json.loads(p.read_text())):
   if predicate(e):return {'source':str(p.relative_to(O)),'pointer':'/'+str(i)}
 return None
findings=[
 {'system':'memos','type':'产品输入处理问题','title':'未知 visibility 枚举返回 200 并存成 PRIVATE','observed':'NOT_A_VISIBILITY 没有触发 400，记录被创建为 PRIVATE。首次失败测试和数据库快照保留，未按成功负例统计。','cause':'server/api/api.go 的 protojson.UnmarshalOptions{DiscardUnknown:true} 丢弃未知枚举；后续走默认 PRIVATE。','decision':'本轮不修改原产品。实验应将未知枚举的拒绝、默认值落库分开建预期；不能以 HTTP 200 判断请求被原样接受。','evidence':find_event('memos',lambda e:e.get('kind')=='http' and isinstance(e.get('request'),dict) and e['request'].get('visibility')=='NOT_A_VISIBILITY')},
 {'system':'miniflux','type':'产品错误语义问题','title':'PostgreSQL 停机被认证层报成 401','observed':'相同凭据在停库期间返回 access unauthorized；恢复数据库后原凭据可继续创建分类，业务表没有部分写入。','cause':'internal/api/middleware.go 凭据查询错误进入 Unauthorized 分支，未区分凭据错误和数据库不可用。','decision':'报告保留实际 401；监控与客户端应结合依赖状态，不能把这次故障解释为用户密码错误。','evidence':find_event('miniflux',lambda e:e.get('kind')=='http' and e.get('status')==401)},
 {'system':'linkding','type':'部署安全边界','title':'内网网页元数据被 SSRF 防护拦截','observed':'首次添加返回 201，但标题为空。允许测试专用 origin.test 后，由原服务实际读取 HTML 并写入标题和描述。','cause':'原版默认阻止内部网络 URL 的元数据抓取。','decision':'只配置 LD_ALLOWED_INTERNAL_HOSTS=origin.test，保留其他地址验证；未把书签创建等同于网页抓取成功。'},
 {'system':'vikunja','type':'部署路径修正','title':'默认 files 目录权限与非 root 用户不匹配','observed':'首次运行启动失败。将正式文件存储配置到专用持久卷 /db/files 后通过。','decision':'修正启动配置和卷属主，未更改业务源码。'},
 {'system':'kanboard','type':'实验读取器修正','title':'SQLite WAL 读取需要目录可创建共享内存文件','observed':'只读挂载会使独立 SQLite 观察器无法打开 WAL 数据库。','decision':'卷目录允许 WAL 共享内存元数据写入；SQLite 连接仍使用 URI mode=ro，不执行修改业务表的 SQL。'},
 {'system':'freshrss','type':'测试基线修正','title':'初装自带 FreshRSS 官方订阅','observed':'第一条业务订阅新增后总订阅数为 2；第一版测试错误假设初始订阅表为空。','decision':'保留初始快照，按新增一条订阅与一条文章的差值断言，未删除原有记录。'},
 {'system':'mealie','type':'实验启动器与客户端修正','title':'挂载路径尾斜杠重复；旧登录路由不适用','observed':'Docker 声明 /app/data/ 与显式 /app/data 被误当作两个目录；旧 /api/users/token 返回 405。','decision':'启动器统一挂载路径比较，依据固定版本源码改用 /api/auth/token。均为实验代码问题，不能归因于产品业务故障。'}]
findings.append({'system':'paperless','type':'原版配置行为与测试预期修正','title':'3.0 起默认允许重复文档','observed':'首次测试中相同 PDF SHA-256 上传两次，第二次仍生成新文档。固定版本 docs/configuration.md 与 consumer.py 证明这是默认行为。','cause':'CONSUMER_DELETE_DUPLICATES 默认 false；只有启用才拒绝消费同哈希输入。','decision':'本轮显式设置 PAPERLESS_CONSUMER_DELETE_DUPLICATES=true 后验证异步拒绝；只删除本次重复输入文件，不删除已有文档。默认行为证据保留，不能泛称产品默认去重。'})
(O/'evidence/findings.json').write_text(json.dumps(findings,ensure_ascii=False,indent=2))
