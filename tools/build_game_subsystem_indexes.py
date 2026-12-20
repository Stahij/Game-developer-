#!/usr/bin/env python3
"""Build broad subsystem discovery indexes from Il2CppDumper-Pro script.json."""
import argparse, collections, csv, json
from pathlib import Path

BUCKETS = {
 "player_progression": ("Player","Experience","Skill","Upgrade","Gold","Reward","Achievement"),
 "ships_naval": ("Ship","Cannon","Battery","Sail","Manifest","Fleet","ShipsManager"),
 "world_navigation": ("Map","Location","Island","Sea","Port","Town","Navigation","Route","Wind"),
 "missions_quests": ("Mission","Quest","Task","Contract","Objective"),
 "economy_trade": ("Trade","Cargo","Market","Price","Buy","Sell","Store","Shop","Goods"),
 "combat_damage": ("Hit","Damage","Collision","Projectile","CannonBall","Mortar","Battle","Fight"),
 "save_cloud": ("Save","Load","CloudSave","Persistent","Profile","PlayerPrefs"),
 "multiplayer": ("Multiplayer","Network","Lobby","Room","Party","Server","Client"),
 "ui_menu": ("Menu","Window","Panel","Button","Dialog","Screen","UI","Hud"),
 "audio_visual": ("Sound","Audio","Music","Camera","Effect","Animation","Particle"),
 "world_ai": ("AI","Behaviour","Behavior","Enemy","Pirate","Patrol","Target"),
}
def owner(name):
    left=name.split("$$",1)[0]
    return left.rsplit(".",1)[-1] if "." in left else left

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("script_json",type=Path)
    ap.add_argument("--out",type=Path,required=True)
    args=ap.parse_args()
    data=json.loads(args.script_json.read_text(encoding="utf-8"))
    methods=data.get("ScriptMethod",[])
    args.out.mkdir(parents=True,exist_ok=True)
    summary={"methods_total":len(methods),
      "methods_with_address":sum(bool(m.get("Address")) for m in methods),
      "unique_symbols":len({m.get("Name","") for m in methods}),"subsystems":{}}
    def write(path, rows, header):
        with path.open("w",encoding="utf-8",newline="") as f:
            w=csv.writer(f,delimiter="\t",lineterminator="\n")
            w.writerow(header); w.writerows(rows)
    all_rows=[]
    for m in methods:
        name=m.get("Name","")
        all_rows.append((f"0x{int(m.get('Address',0)):X}",name,m.get("Signature",""),m.get("TypeSignature",""),owner(name)))
    all_rows.sort(key=lambda r:(r[4],r[1],r[0]))
    write(args.out/"all-methods.tsv",all_rows,["rva","symbol","signature","type_signature","class_guess"])
    for bucket,keys in BUCKETS.items():
        selected=[m for m in methods if any(k.casefold() in m.get("Name","").casefold() for k in keys)]
        counts=collections.Counter(owner(m.get("Name","")) for m in selected)
        rows=sorted(((f"0x{int(m.get('Address',0)):X}",m.get("Name",""),m.get("Signature",""),owner(m.get("Name",""))) for m in selected),key=lambda r:(r[3],r[1],r[0]))
        write(args.out/(bucket+".tsv"),rows,["rva","symbol","signature","class_guess"])
        summary["subsystems"][bucket]={"matching_method_records":len(selected),"distinct_class_name_guesses":len(counts),"top_classes":[{"class":n,"method_records":c} for n,c in counts.most_common(40)]}
    (args.out/"subsystem-summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=="__main__": main()
