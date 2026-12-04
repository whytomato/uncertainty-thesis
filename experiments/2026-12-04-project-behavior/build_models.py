"""Render the manually reviewed transitions, resolving every source citation against the pinned checkout."""
from collections import defaultdict
import csv
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
CATALOG=ROOT/"data/repositories/modeled-systems"


def transitions(system):
    base=CATALOG/system
    if system=="aks-store":
        base=base/"src"
    with (HERE/(system+".psv")).open(encoding="utf-8-sig") as fh:
        rows=list(csv.DictReader(fh,delimiter="|"))
    events=set()
    for row in rows:
        name=row["file"]
        matches=[base/name] if "/" in name else list(base.rglob(name))
        if len(matches)!=1 or not matches[0].is_file():
            raise ValueError((system,name,matches))
        path=matches[0]
        lines=path.read_text(encoding="utf-8").splitlines()
        line=next((i for i,text in enumerate(lines,1) if row["anchor"] in text),None)
        if not line:
            raise ValueError((path,row["anchor"]))
        event=(row["region"],row["event"])
        if event in events:
            raise ValueError(event)
        events.add(event)
        row["source"]=path.relative_to(ROOT).as_posix()
        row["line"]=line
    return rows


def render(system):
    rows=transitions(system)
    groups=defaultdict(list)
    for row in rows:
        groups[row["region"]].append(row)
    package={"petclinic":"PetclinicBehavior","aks-store":"AksStoreBehavior"}[system]
    model=[f"package {package} {{"]
    titles={"petclinic":"Petclinic","aks-store":"AKS Store"}
    guide=[f"# {titles[system]} 项目行为模型","",
           "下表按业务对象分组。每行记录一个操作在给定前态下产生的后态或可观察结果。相同状态名的自环允许读回或重复操作；名称只在所在分组内有效。源码链接定位到固定版本。各分组通过主人 ID、宠物 ID、商品 ID 或订单 ID 对接。","",
           f"[SysML v2 文件]({system}.sysml) · [实测记录与范围](README.md)",""]
    initials={"Owner":"Unselected","Pet":"NoPet","Visit":"NoVisits","Profile":"Requested","Vets":"Idle",
              "Chat":"Idle","Tools":"Ready","VetIndex":"Empty","Navigation":"Home","Catalog":"Absent","Cart":"Empty",
              "Order":"Draft","Admin":"List","AdminProduct":"Home","Assistant":"Idle","Simulation":"Idle","Storefront":"Home"}
    for region,items in groups.items():
        model.append(f"    state def {region}Behavior {{")
        states=dict.fromkeys(s for row in items for s in (row["from"],row["to"]))
        assert initials[region] in states
        model.append(f"        entry; then s{initials[region]};")
        for state in states:
            model.append(f"        state s{state};")
        guide.extend([f"## {region}","","| 前态 | 操作 | 后态 | 行为与来源 |","| --- | --- | --- | --- |"])
        for row in items:
            start,event,end=row["from"],row["event"],row["to"]
            path,line=row["source"],row["line"]
            model.append(f"        transition t{event} first s{start} accept {region}{event} then s{end};")
            link=f"https://github.com/whytomato/uncertainty-thesis/blob/b6751f77eacef508064ea83a968714fd861e2280/{path}#L{line}"
            guide.append(f"| {start} | {event} | {end} | {row['effect']}。[源码]({link}) |")
        model.append("    }")
        for row in items:
            model.append(f"    item def {region}{row['event']} {{")
            effect = row["effect"].replace("*/", "任意主人/")
            model.append(f"        doc /* {effect}。{row['source']}:{row['line']} */")
            model.append("    }")
        guide.append("")
    flows = {
        "petclinic": {
            "RegisterAndRevisit": ["Owner.Register","Pet.AddToOwner","Visit.RegisterVisit","Owner.SwitchOwner","Profile.JoinVisits"],
            "ReadWhenVisitsUnavailable": ["Owner.SelectExisting","Profile.VisitsUnavailable"],
            "ChatToolWriteAndRead": ["Chat.Submit","Tools.AddPet","Chat.ProviderReply","Owner.SelectExisting"],
        },
        "aks-store": {
            "CatalogToProcessedOrder": ["AdminProduct.Save","Catalog.Create","AdminProduct.SaveOK","Cart.AddItem","Cart.Checkout","Order.Publish","Order.Consume","Order.PersistThenAck","Admin.ClickComplete","Order.UpdateStatus","Order.ReadBack"],
            "VirtualOrder": ["Simulation.VirtualCustomer","Order.Publish","Order.Consume","Order.PersistThenAck","Order.FetchPending","Simulation.VirtualWorker","Order.UpdateStatus","Order.ReadBack"],
        },
    }
    for name,steps in flows[system].items():
        model.append(f"    action def {name} {{")
        model.append("        first start;")
        for step in steps:
            region,event=step.split(".")
            row=next(r for r in groups[region] if r["event"]==event)
            model.append(f"        then action step{region}{event} {{ doc /* {region}Behavior::t{event}; {row['source']}:{row['line']} */ }}")
        model.extend(["        then done;","    }"])
    model.append("}")
    return "\n".join(model) + "\n", "\n".join(guide).rstrip() + "\n"


if __name__=="__main__":
    for name in ("petclinic","aks-store"):
        model,guide=render(name)
        (HERE/(name+".sysml")).write_bytes(model.encode("utf-8"))
        (HERE/(name+".md")).write_bytes(guide.encode("utf-8"))
        print(name,len(transitions(name)))
