#!/usr/bin/env python3
"""CIDR migration figures and deterministic, offline teaching models."""
from pathlib import Path
from ipaddress import ip_network
from itertools import product
import html,json,xml.etree.ElementTree as ET

R=Path(__file__).resolve().parents[1]
D=R/'public/figures/journals'
L={}
B='#e3edf6';G='#e0eee4';A='#f4e8ce';F='#f6dfda';INK='#253c51';M='#5e7387'

def t(x,y,e,k=None,s=20,w=500,a='start',c=INK):
 L.setdefault(e,k if k is not None else e)
 return f'<text x="{x}" y="{y}" font-family="Inter,Noto Sans KR,Arial,sans-serif" font-size="{s}" font-weight="{w}" text-anchor="{a}" fill="{c}">{html.escape(e)}</text>'

def rect(x,y,w,h,fill=B,stroke='#a9bbc9'):
 return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" stroke="{stroke}"/>'

def arrow(d,dash=False):
 return f'<path d="{d}" fill="none" stroke="#7793a8" stroke-width="2" marker-end="url(#a)"'+(' stroke-dasharray="6 4"' if dash else '')+'/>'

def node(x,y,w,h,e,k,sub=None,ks=None,c=B):
 v=rect(x,y,w,h,c)+t(x+w/2,y+(28 if sub else h/2+7),e,k,21,700,'middle')
 if sub:v+=t(x+w/2,y+53,sub,ks,16,500,'middle',M)
 return v

def fig(name,e,k,sub,ks,v,h):
 s=f'<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="{h}" viewBox="0 0 1120 {h}" role="img" aria-label="{html.escape(e)}"><defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="#7793a8"/></marker></defs>'
 s+=rect(1,1,1118,h-2,'#fff','#d0dce5')+t(40,48,e,k,28,750)+t(40,79,sub,ks,17,c=M)+v+t(40,h-17,'Teaching model · not historical topology or measurements','설명용 모델 · 실제 배치 및 측정값 아님',14,c=M)+'</svg>\n'
 f=D/f'cidr-{name}.svg';f.write_text(s);ET.parse(f)

# MODEL_START
pool=ip_network('198.18.0.0/16')  # synthetic benchmarking address space
narrow=list(pool.subnets(new_prefix=24))
wide=list(pool.subnets(new_prefix=22))
assert len(narrow)==256 and len(wide)==64
assert sum(n.num_addresses for n in narrow)==pool.num_addresses
assert sum(n.num_addresses for n in wide)==pool.num_addresses
overlap_count=0
for i,w in enumerate(wide):
 members=[n for n in narrow if n.overlaps(w)]
 assert members==narrow[4*i:4*i+4]
 assert all(n.subnet_of(w) for n in members)
 overlap_count+=len(members)
assert overlap_count==256
assert all(not a.overlaps(b) for a,b in zip(wide,wide[1:]))
for s in range(251):
 demand=100+4*s
 assert (demand<=800)==(s<=175)
 assert (demand<=253)==(s<=38)
 assert (demand<=1021)==(s<=230)
assert 100+4*150==700 and 800-700==100
assert 253<700<=1021

# One-writer gate. The backup identity must match, not merely be present.
def can_start(source_stopped,final_backup,restored_backup,dependencies_ready,binding_ready):
 return (source_stopped and final_backup is not None
         and restored_backup==final_backup and dependencies_ready and binding_ready)
allowed=0
for stopped,backup,restored,deps,binding in product((False,True),repeat=5):
 selected='final' if backup else None
 actual='final' if restored else 'earlier'
 result=can_start(stopped,selected,actual,deps,binding)
 expected=(stopped,backup,restored,deps,binding)==(True,True,True,True,True)
 assert result==expected
 allowed+=bool(result)
assert allowed==1
assert not can_start(True,'final','earlier',True,True)
assert not can_start(False,'final','final',True,True)
assert not can_start(True,None,None,True,True)
assert can_start(True,'final','final',True,True)
print('PASS: 256 narrow blocks, 64 wide blocks, 16384 overlap comparisons; 753 session-budget checks; 32 handover combinations and 4 restore-identity checks')
# MODEL_END

# 01: demand versus independent ceilings
v=node(40,120,280,78,'Fixed workload','고정 워크로드','100 Pods','Pod 100개')
v+=t(344,166,'+','+',28,700,'middle')
v+=node(370,120,390,78,'Session sandboxes','세션 샌드박스','4 Pods × 150 sessions','Pod 4개 × 세션 150개')
v+=arrow('M760 159H810')+node(810,120,270,78,'Demand','수요','700 Pods','Pod 700개',A)
v+=t(40,248,'Illustrative limits for a single node','가상 노드의 독립적인 상한',21,700)
for i,(e,k,num,c) in enumerate([('/24 IP budget','/24 IP 예산',253,F),('Scheduling slots','스케줄링 슬롯',800,B),('/22 IP budget','/22 IP 예산',1021,G)]):
 y=275+i*72
 v+=t(40,y+30,e,k,19,650)+rect(310,y,650*num/1021,42,c)+t(325+650*num/1021,y+29,str(num),s=19,w=750)
v+='<path d="M'+str(310+650*700/1021)+' 263V463" stroke="#98642f" stroke-width="2" stroke-dasharray="5 4"/>'
v+=t(40,500,'700 Pods fit the example scheduler and /22 budget, not /24.','Pod 700개는 예시 슬롯 및 /22 예산 이내지만 /24 예산을 초과한다.',20,700)
fig('01-demand','Session demand and capacity','세션 수요와 수용량','Raw IP budgets and Pod slots are independent','IP 할당 예산과 Pod 슬롯은 별개의 제약',v,550)

# 02: allocation overlap geometry
v=t(40,132,'Four existing /24 blocks','기존 /24 블록 네 개',21,700)
for i in range(4):
 x=40+i*260
 v+=node(x,160,250,80,f'/24 block {i+1}',f'/24 블록 {i+1}','256 addresses','주소 256개')
 v+=arrow(f'M{x+125} 240V300',True)
v+=node(40,300,1030,86,'One overlapping /22 block','기존 범위를 포함하는 /22 블록','1,024 addresses','주소 1,024개',A)
v+=t(40,441,'Fixed /16 pool: 256 × /24 or 64 × /22','고정 /16 공간: /24 256개 또는 /22 64개',22,700)
v+=t(40,473,'Reallocation requires consistent ownership across the entire pool.','새 주소 할당은 전체 공간에서 소유권 일관성을 유지해야 한다.',19,c=M)
fig('02-prefix','Node prefix and address ownership','노드 Prefix와 주소 소유권','Four times the raw space per node; one quarter as many blocks','노드당 주소 공간 4배 · 노드 블록 수 4분의 1',v,525)

# 03: sequential host and dependency transfer
v=t(40,132,'Prepare before interruption','중단 전 사전 준비',21,700)
v+=node(40,155,500,78,'Source cluster','기존 클러스터','Serving existing workloads','기존 워크로드 제공')
v+=node(580,155,500,78,'Destination cluster','신규 클러스터','Independent allocation domain','독립적인 주소 할당 영역',G)
v+=arrow('M540 194H580',True)
v+=t(40,288,'Cold cutover and host transfer','Cold Cutover 및 서버 이전',21,700)
steps=[('Stage DR volumes','DR Volume 준비'),('Move storage hosts','스토리지 서버 이전'),('Recover MinIO / Nexus','MinIO / Nexus 복구'),('Move remaining servers','잔여 Server 이전'),('Restore service access','서비스 접근 복구')]
for i,(e,k) in enumerate(steps):
 y=312+i*70
 v+=node(140,y,840,54,e,k,c=G if i in (2,4) else B)
 if i<4:v+=arrow(f'M560 {y+54}V{y+70}')
fig('03-stages','Replacement-cluster migration','신규 클러스터 기반 이전','Illustrative sequencing; physical topology omitted','작업 순서의 개념도 · 실제 물리 배치 생략',v,700)

# 04: data handover
v=node(40,118,500,76,'Source writer','기존 Writer','Active before cutover','전환 전 쓰기 수행')
v+=node(580,118,500,76,'Destination DR volume','목적지 DR Volume','Standby; no application writes','Standby · 앱 쓰기 없음',G)
v+=arrow('M540 156H580',True)
v+=t(40,250,'Handover conditions','전환 조건',21,700)
for i,(e,k) in enumerate([('Stop source writes','기존 쓰기 중단'),('Select final backup','최종 백업 선택'),('Restore matching backup','동일 백업 복원'),('Verify binding and dependencies','Binding 및 의존성 확인')]):
 y=274+i*66;v+=node(110,y,900,52,e,k,c=A if i==0 else B)
 if i<3:v+=arrow(f'M560 {y+52}V{y+66}')
v+=arrow('M560 524V554')+node(280,554,560,64,'Activate destination writer','목적지 Writer 활성화',c=G)
v+=t(40,659,'Do not restart the old writer after new writes begin.','신규 쓰기 시작 이후 기존 Writer를 다시 시작하지 않는다.',20,700)
fig('04-dr','Backup-based writer handover','백업 기반 Writer 전환','A restored backup must be the intended final restore point','복원된 백업과 최종 복구 지점이 일치해야 한다',v,710)

# 05: dependency graph
v=node(40,122,330,78,'Local object data','로컬 객체 데이터','Preserve disk and path','디스크 및 경로 보존')
v+=arrow('M370 161H395')+node(395,122,330,78,'MinIO','MinIO','Object storage API','객체 저장소 API',G)
v+=arrow('M725 161H750')+node(750,122,330,78,'Nexus','Nexus','Private image registry','내부 이미지 저장소',G)
v+=node(40,265,330,78,'Longhorn restore','Longhorn 복원','Registry persistent state','Registry 영속 상태')
v+=arrow('M370 304H915V200')
v+=node(395,406,330,78,'Dependent workloads','의존 워크로드','Image pull and startup','이미지 Pull 및 기동',G)
v+=arrow('M915 200V445H725')
v+=rect(40,530,1040,72,A,'#c4aa77')+t(60,558,'Bootstrap images must remain available without the recovering registry.','복구 중인 Registry 없이도 Bootstrap 이미지를 사용할 수 있어야 한다.',20,700)+t(60,584,'Preserve data ownership, then restore the dependency chain.','데이터 소유권을 보존한 다음 의존성 순서에 맞게 복구한다.',17,c=M)
fig('05-dependencies','Storage and registry dependencies','스토리지와 Registry 의존성','Object data and block-volume state have distinct recovery paths','객체 데이터와 Block Volume의 복구 경로는 다르다',v,650)

# 06: acceptance layers
rows=[('Allocation','주소 할당','Node CIDRs and Pod slots','Node CIDR 및 Pod 슬롯'),('Forwarding','패킷 전달','Cross-node traffic, DNS, Services','노드 간 통신, DNS, Service'),('Persistent state','영속 상태','Volume identity and real I/O','볼륨 식별자 및 실제 I/O'),('Dependency recovery','의존성 복구','Object API and image pulls','Object API 및 이미지 Pull'),('Application behavior','앱 동작','Representative requests and data','대표 요청 및 기존 데이터'),('Capacity envelope','수용량 검증','Churn, latency and recovery headroom','생성·종료 부하, 지연, 복구 여유')]
v=''
for i,(e,k,a,ak) in enumerate(rows):
 y=118+i*79
 v+=node(40,y,430,62,e,k)+arrow(f'M470 {y+31}H510')+node(510,y,570,62,a,ak,c=G)
v+=t(40,625,'Service recovery does not itself establish maximum sustainable capacity.','서비스 복구 자체로 최대 지속 가능 수용량을 입증할 수는 없다.',20,700)
fig('06-evidence','Migration acceptance boundaries','마이그레이션 검증 경계','Each boundary needs its own evidence','각 검증 경계에 별도의 증거가 필요하다',v,675)

# Additional explanatory diagrams and independent, executable design checks.
# MODEL_EXPANSION_START
def feasible_sessions(fixed,per_session,slots,ips,churn):
    return max(0,min((slots-fixed)//per_session,(ips-fixed-churn)//per_session))
checks=0
for fixed,per_session,slots,ips,churn in product((50,100,150),(1,2,4,8),(220,800),(253,509,1021),(0,20,50)):
    expected=max(0,min((slots-fixed)//per_session,(ips-fixed-churn)//per_session))
    actual=feasible_sessions(fixed,per_session,slots,ips,churn)
    assert expected==actual
    assert fixed+actual*per_session<=slots
    assert fixed+actual*per_session+churn<=ips
    assert fixed+(actual+1)*per_session>slots or fixed+(actual+1)*per_session+churn>ips
    checks+=1
assert feasible_sessions(100,4,800,253,20)==33
assert feasible_sessions(100,4,800,509,20)==97
assert feasible_sessions(100,4,800,1021,20)==175
# Synthetic independent recovery graph, not a historical inventory.
graph={'foundation':set(),'local-data':{'foundation'},'volume-restore':{'foundation'},
       'object-store':{'local-data'},'registry':{'object-store','volume-restore'},
       'application':{'registry','volume-restore'},'client-access':{'application'}}
# Enumerate all 7! possible orders and independently check the valid schedules.
from itertools import permutations
valid=[]
for order in permutations(graph):
    seen=set()
    for step in order:
        if not graph[step]<=seen:break
        seen.add(step)
    if len(seen)==len(graph):valid.append(order)
assert len(valid)==3
assert all(o.index('object-store')<o.index('registry')<o.index('application') for o in valid)
assert all(o.index('volume-restore')<o.index('registry') for o in valid)
# Binding names alone are insufficient: backing disk, path, destination placement,
# and claim association must all agree in this deliberately small gate model.
def local_binding(disk,path,node,claim):
    return disk and path and node and claim
binding_count=sum(local_binding(*bits) for bits in product((False,True),repeat=4))
assert binding_count==1
assert not local_binding(False,True,True,True)
# Transfer term arithmetic, excluding all operational overhead.
assert round(500*1024/100/60,1)==85.3
assert round(20*1024/100/60,1)==3.4
print(f'PASS: {checks} additional session-envelope cases; 5040 dependency orders ({len(valid)} valid); 16 local-binding gates; 2 transfer calculations')
# MODEL_EXPANSION_END

# 07: compare session bounds and show the limiting term.
v=t(40,132,'Fixed demand: 100 Pods · 4 Pods/session · 20 IPs reserved','고정 Pod 100개 · 세션당 Pod 4개 · IP 여유 20개',20,700)
v+=t(40,164,'Example scheduler: 800 slots → 175 sessions','예시 스케줄러: 800 슬롯 → 세션 175개',18,c=M)
for i,(prefix,ips) in enumerate([('/24',253),('/23',509),('/22',1021)]):
 y=205+i*100
 n=feasible_sessions(100,4,800,ips,20)
 v+=t(40,y+30,prefix,s=23,w=750)
 v+=rect(150,y,700,47,'#eef3f7')
 v+=rect(150,y,700*n/175,47,G if prefix=='/22' else A)
 v+=t(165+700*n/175,y+30,str(n),s=22,w=750)
 v+=t(40,y+72,'Address bound' if prefix!='/22' else 'Scheduler bound','주소 할당 상한' if prefix!='/22' else '스케줄링 상한',17,c=M)
v+=t(40,543,'A larger subnet removes an address constraint; it does not add CPU or RAM.','더 넓은 서브넷은 주소 제약을 완화하며 CPU나 RAM을 늘리지는 않는다.',20,700)
fig('07-session-envelope','Session capacity envelope','세션 수용량 범위','Illustrative session counts with a cleanup reserve','주소 회수 여유를 포함한 가상 세션 수',v,595)

# 08: allocation versus service addressing
v=node(40,122,500,80,'Cluster Pod CIDR','클러스터 Pod CIDR','Pool of node subnets','노드별 서브넷의 전체 공간')
v+=node(580,122,500,80,'Service CIDR','Service CIDR','Virtual service address pool','가상 Service 주소 공간',G)
v+=arrow('M290 202V236')+node(40,236,500,80,'Node PodCIDR','Node PodCIDR','Controller-assigned ownership','제어면이 할당한 주소 소유권')
v+=arrow('M830 202V236')+node(580,236,500,80,'ClusterIP and DNS','ClusterIP 및 DNS','Service virtual address','Service 가상 주소',G)
v+=arrow('M290 316V350')+node(40,350,500,80,'CNI sandbox IPs','CNI 샌드박스 IP','Node-local address allocation','노드의 주소 할당')
v+=arrow('M830 316V350')+node(580,350,500,80,'Endpoint translation','Endpoint 주소 변환','Service to backend Pod','Service에서 Backend Pod로',G)
v+=t(40,478,'The pools must not overlap; DNS belongs to the Service range.','두 주소 공간은 겹치지 않아야 하며 DNS는 Service 범위에 속한다.',20,700)
fig('08-network-contract','Three network allocation boundaries','세 가지 네트워크 할당 경계','Node ownership and virtual Service addresses solve different problems','노드 주소 소유권과 가상 Service 주소는 역할이 다르다',v,530)

# 09: migration design decision
rows=[('Modify existing cluster','기존 클러스터 수정','Mixed allocation state','혼합 주소 할당 상태',F),
      ('Re-register within source','기존 환경에서 재등록','Allocator consistency','할당기 일관성',A),
      ('Build replacement cluster','신규 클러스터 구성','Explicit state transfer','명시적 상태 이전',G)]
v=''
for i,(e,k,sub,ks,c) in enumerate(rows):
 y=126+i*113
 v+=node(40,y,500,80,e,k,c=c)+arrow(f'M540 {y+40}H580')+node(580,y,500,80,sub,ks,c=c)
v+=rect(40,490,1040,65,G)+t(60,530,'Selected: establish the new allocation domain before migrating workloads.','선택: 신규 주소 할당 영역을 먼저 구성한 뒤 워크로드 이전.',20,700)
fig('09-choice','Choosing the migration boundary','마이그레이션 경계의 선택','Trade existing API identity for a clean allocation domain','기존 API 정체성 대신 독립된 주소 할당 영역 확보',v,605)

# 10: state ownership inventory
rows=[('Desired resources','선언 리소스','Reconcile','재구성'),
 ('Runtime identity','런타임 정체성','Recreate','재생성'),
 ('Replicated volumes','복제 볼륨','Backup and restore','백업 및 복원'),
 ('Local data','로컬 데이터','Preserve and bind','보존 및 Binding'),
 ('Application state','애플리케이션 상태','Recover membership','멤버 상태 복구'),
 ('Private artifacts','내부 소프트웨어','Restore dependencies','의존성 복구'),
 ('Client access','클라이언트 접근','Reconcile exposure','접근 경로 재구성')]
v=t(40,130,'State ownership','상태 소유권',21,700)+t(610,130,'Transfer mechanism','이전 방식',21,700)
for i,(e,k,a,ak) in enumerate(rows):
 y=150+i*69
 v+=node(40,y,490,53,e,k)+arrow(f'M530 {y+26.5}H580')+node(580,y,500,53,a,ak,c=G)
fig('10-state-map','State inventory and transfer mechanisms','상태 분류와 이전 방식','Manifests and durable data are different assets','선언 설정과 영속 데이터는 서로 다른 이전 대상',v,680)

# 11: control plane ownership
v=t(40,132,'Within a cluster','클러스터 내부',21,700)
v+=node(40,155,320,77,'Volume engine','볼륨 Engine','Source ownership','기존 소유권')
v+=arrow('M360 193H405')+node(405,155,320,77,'Replica A','Replica A','Snapshot chain','Snapshot 체인')
v+=arrow('M200 232V260H925V232')+node(770,155,310,77,'Replica B','Replica B','Same volume context','동일 볼륨 컨텍스트')
v+=t(40,300,'Across clusters','클러스터 간 이전',21,700)
v+=node(40,325,320,77,'Source snapshot','기존 Snapshot','Defined restore point','명시적 복구 지점')
v+=arrow('M360 363H405')+node(405,325,320,77,'Backup target','Backup Target','Transfer boundary','이전 경계',G)
v+=arrow('M725 363H770')+node(770,325,310,77,'Destination DR','목적지 DR','New volume ownership','신규 볼륨 소유권',G)
v+=t(40,476,'Moving a replica file is not importing its volume identity.','Replica 파일을 옮기는 것만으로 볼륨의 정체성이 이전되지는 않는다.',20,700)
fig('11-replica-vs-backup','Replica placement versus recovery','Replica 배치와 복구','Backup data crosses the storage control-plane boundary','백업 데이터는 스토리지 제어면 경계를 넘는다',v,530)

# 12: incremental staging with example transfer calculations
v=t(40,130,'Preparation period','사전 준비 기간',21,700)+t(800,130,'Final cutover','최종 전환',21,700)
for i,(e,k,sub,ks) in enumerate([('Initial backup','초기 백업','Base data','기본 데이터'),('Later backup','이후 백업','Changed blocks','변경 블록'),('Final backup','최종 백업','Last changes','마지막 변경량')]):
 x=40+i*360
 v+=node(x,155,320,78,e,k,sub,ks)
 v+=arrow(f'M{x+160} 233V273')
 v+=node(x,273,320,78,'DR restoration','DR 복원','Standby copy','Standby 복구본',G)
 if i<2:v+=arrow(f'M{x+320} 312H{x+360}')
v+=t(40,411,'Example: 500 GiB logical data · 20 GiB remaining · 100 MiB/s','예시: 논리 데이터 500 GiB · 잔여 20 GiB · 100 MiB/s',19,700)
v+=node(40,433,500,78,'Full transfer term','전체 전송 시간 항','85.3 minutes','85.3분',A)
v+=node(580,433,500,78,'Final transfer term','최종 전송 시간 항','3.4 minutes','3.4분',G)
fig('12-incremental','Staged incremental restoration','단계별 증분 복원','Idealized transfer arithmetic, excluding overhead','부가 비용을 제외한 이상적인 전송 계산',v,570)

# 13: error diagnosis separated into observation and recovery
v=t(40,130,'Observed preparation errors','사전 준비 중 발생한 오류',21,700)+t(610,130,'Investigation','조사 및 대응',21,700)
rows=[('Backup error','백업 오류','Identify usable restore points','사용 가능한 복구 지점 식별'),
 ('Unknown replica','Unknown Replica','Review source availability','원본 Replica 가용성 확인'),
 ('Unsupported block size','지원하지 않는 Block Size','Compare configured sizes','설정된 Block Size 비교'),
 ('DR creation failure','DR 생성 실패','Select backups individually','개별 백업 선택')]
for i,(e,k,a,ak) in enumerate(rows):
 y=150+i*88
 v+=node(40,y,500,63,e,k,c=F)+arrow(f'M540 {y+31.5}H580')+node(580,y,500,63,a,ak)
v+=arrow('M830 477V505')+node(160,505,800,76,'Recovery volumes prepared','복구 볼륨 준비','Latest available backup per volume','볼륨별 최신 사용 가능 백업',G)
fig('13-dr-diagnosis','Backup and DR recovery diagnosis','백업 및 DR 복구 과정','Separate error evidence from the successful restore path','오류 증거와 복원에 성공한 경로를 구분',v,630)

# 14: transition boundary
v=node(40,120,500,76,'Source writer owns data','기존 Writer의 데이터 소유권','Destination is standby','목적지는 Standby')
v+=arrow('M290 196V232')+node(40,232,500,70,'Stop source writes','기존 쓰기 중단',c=A)
v+=arrow('M290 302V338')+node(40,338,500,70,'Final recovery point','최종 복구 지점',c=A)
v+=arrow('M540 373H580')+node(580,338,500,70,'Matching restore and binding','동일 복구 지점 및 Binding',c=G)
v+=arrow('M830 408V444')+node(580,444,500,70,'Destination writer starts','신규 Writer 실행',c=G)
v+=t(40,464,'Before destination writes','신규 쓰기 전',19,700)
v+=t(40,492,'Source may remain a fallback.','기존 상태로 복귀 가능성 검토.',17,c=M)
v+=t(40,575,'After new writes: reconcile histories before any reversal.','신규 쓰기 이후: 복귀하려면 데이터 이력을 먼저 조정해야 한다.',20,700)
fig('14-cutover-gates','Writer ownership and rollback boundary','Writer 소유권과 복귀 경계','One writer, matching restore point and ready dependencies','단일 Writer, 일치하는 복구 지점, 준비된 의존성',v,625)

# 15: local disk binding
v=node(40,122,500,78,'Source workload claim','기존 워크로드 Claim','Old Kubernetes identity','기존 Kubernetes 정체성')
v+=node(580,122,500,78,'Destination claim','목적지 Claim','New workload identity','신규 워크로드 정체성',G)
v+=arrow('M290 200V240')+node(40,240,500,78,'Old PV association','기존 PV 연결','Original node and path','기존 노드 및 경로')
v+=arrow('M830 200V240')+node(580,240,500,78,'New PV association','신규 PV 연결','Correct node and path','올바른 노드 및 경로',G)
v+=arrow('M290 318V370H560V410',True)+arrow('M830 318V370H560V410')
v+=node(160,410,800,80,'Preserved filesystem and data','보존한 파일시스템 및 데이터','Same backing disk, directory and contents','동일 하위 디스크, 디렉터리 및 데이터',G)
v+=t(40,546,'Retain policy is not a substitute for preserving the actual filesystem.','Retain 정책만으로 실제 파일시스템 보존을 대신할 수는 없다.',20,700)
fig('15-local-binding','Local volume identity across clusters','클러스터 간 로컬 볼륨 정체성','Binding and actual disk identity must agree','Binding과 실제 디스크 정체성이 일치해야 한다',v,595)

# 16: abstract physical storage host
v=t(40,130,'One reused physical host','재사용하는 가상의 물리 서버',21,700)
v+=rect(40,155,1040,320,'#f4f7fa','#b8c6d1')
for i,(e,k,sub,ks,c) in enumerate([('Runtime state','런타임 상태','New cluster ownership','신규 클러스터 소유권',B),('Local object data','로컬 객체 데이터','Preserved backing store','기존 실제 데이터 보존',G),('Replica store','Replica 저장 공간','Destination disk placement','목적지 디스크 배치',A)]):
 x=60+i*340
 v+=node(x,195,320,110,e,k,sub,ks,c=c)
v+=t(60,363,'Node registration','노드 등록',19,700)+arrow('M285 356H390')
v+=t(420,363,'Disk configuration','디스크 구성',19,700)+arrow('M690 356H775')
v+=t(805,363,'Replica eligibility','Replica 배치 가능성',19,700)
v+=t(60,430,'Preserve the data; establish destination ownership and placement independently.','데이터를 보존하고 신규 환경의 소유권과 배치 조건을 각각 확립한다.',19,c=M)
fig('16-placement','Runtime and storage placement','런타임과 저장소 배치','Storage role is more than Kubernetes node readiness','노드 Ready 상태만으로 저장소 역할이 확보되지는 않는다',v,525)

q=R/'i18n/svg-ko-overrides.json'
catalog=json.loads(q.read_text())
for e,k in L.items():catalog.setdefault(e,k)
q.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')
print(f'16 native SVGs; {len(L)} labels')
