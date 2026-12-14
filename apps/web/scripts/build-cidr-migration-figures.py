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

q=R/'i18n/svg-ko-overrides.json'
catalog=json.loads(q.read_text())
for e,k in L.items():catalog.setdefault(e,k)
q.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n')
print(f'6 native SVGs; {len(L)} labels')
