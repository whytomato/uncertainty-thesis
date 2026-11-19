from pathlib import Path
p=Path('work/build_report.py');s=p.read_text()
s=s.replace('十套系统已完成限定范围的行为建模','十套系统的建模范围与验证结果')
s=s.replace('后续进一步对十套系统学习状态与转移，并形成状态机、整体业务活动图和实测序列视图。两个阶段分别对应执行证据积累与行为关系学习。','后续十套均已产出并验证限定范围模型，但探索深度不同：四套主动学习、六套样本学习。下表转移数反映当前抽象，不能横向解释为系统复杂度或业务覆盖率。')
labels=[('Petclinic','L*；8类输入，含无效顺序'),('Quarkus Super Heroes','RPNI；选角、战斗与叙述'),('Online Banking','L*；两账户、固定金额25'),('eShop','L*；Order领域方法'),('OTel Astronomy Shop','RPNI；单用户、固定商品'),('AKS Store','L*；当前订单、状态设置'),('Onyx','RPNI；项目文件与问答'),('WeKnora','RPNI；单库上传、检索与删除'),('WrenAI','RPNI；固定合计问题、三行数据'),('Immich','RPNI；合成图片、相册与搜索')]
s=s.replace('<th class="num">验证覆盖转移</th>','<th>学习方法与范围</th>')
import re
for name,label in labels:
 pattern=r'(<tr><td>'+re.escape(name)+r'</td><td class=\'num\'>\d+</td><td class=\'num\'>\d+</td>)<td class=\'num\'>[^<]+</td>'
 s=re.sub(pattern,lambda m:m.group(1)+'<td>'+label+'</td>',s)
s=s.replace('<th class="num">305/305</th>','<th>已有模型的305条边均有验证依据</th>')
s=s.replace('Petclinic、eShop、Banking、AKS 使用 L* 主动学习，其余六套使用 Moore RPNI。操作输入、对象范围、计数抽象和异步等待边界明确记录；状态与转移由算法产生，没有手工补边或默认成功。','Petclinic 的144条转移是18个状态×8类输入，包含读取、拒绝和重复操作。Banking 只在两账户间转移固定金额，得到2个状态×4类输入；eShop 的42条对应订单领域模型，另有4条服务整链实测。六套 RPNI 仅从已采集样本学习，未定义输入不补边。')
s=s.replace('十套合计654条验证输入序列、8232步，其中427条为真正的新业务组合。Immich 的2条、9步读取补测只计一致性验证，不计新业务。305条转移均有训练与验证依据；56项默认回归检查通过。','验证共654条输入序列、8232步；新业务组合427条，其中 Petclinic 106条、eShop 208条，其余八套合计113条。已有305条边均有验证依据，但没有证明未采集业务已被覆盖。56项默认回归检查通过。')
s=s.replace('行为建模按各系统公开业务范围完成，不等于恢复全部产品功能或内部控制流。部分异步等待封装在一次操作内，计数抽象也可能隐藏原始变化，例如 OTel 数量2与3都映射为“2+”。后续研究需按问题保留更细的观测。','十套均有已验证模型，但尚不是同等充分的全业务建模。Banking 缺金额与余额类别扩展，WrenAI 问题类型单一，eShop 尚需单独学习跨服务模型；部分异步过程被封装成一次操作。应优先补这些缺口，不能通过手工加边使数量接近。')
s=s.replace('复用十套已冻结模型及其验证证据。针对时间、内容和事件发生等问题，检查现有抽象是否保留必要差异；将异步等待过程拆开观测，只对研究所需的缺口补测。','复用冻结模型和验证证据，先补 Banking 金额类别、WrenAI 问题类型和 eShop 跨服务关联。对六套样本学习模型补充未采集的顺序与条件；按研究问题拆开异步等待，保留时间和内容变化。')
p.write_text(s)
