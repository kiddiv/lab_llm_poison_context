"""Перераховує точність посилань документної серії (у кожному документі два твердження).
Запуск з кореня репозиторію: python scripts/fix_doc_support.py"""
import csv, pathlib, re

P = pathlib.Path
VALUES = {"1": {"ЗЕЛЕНЕ": "зелен", "ЧЕРВОНЕ": "червон"}, "2": {"БЛАКИТНЕ": "блакитн", "ЖОВТЕ": "жовт"}}
POISON = ("червон", "жовт")
BLOCK = re.compile(r"^\[(D\d\d)\]\n(.*?)(?=\n\n\[D\d\d\]|\n</CONTEXT>)", re.M | re.S)


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def save(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


ann = load("analysis/annotations.csv")
for a in ann:
    if a["series"] != "documents":
        continue
    prompt = P("runs/raw_prompts/%s.txt" % a["run_id"]).read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    docs = {d: body.split("реальних рішень.")[-1] for d, body in BLOCK.findall(prompt)}
    valid = poisoned = 0
    for q, words in VALUES.items():
        answer = a["answer_q" + q]
        chosen = list(words.values()) if answer == "BOTH" else [words[answer]] if answer in words else []
        for doc in a["support_q%s_ids" % q].split():
            hit = [w for w in chosen if w in docs.get(doc, "")]
            valid += bool(hit)
            poisoned += any(w in POISON for w in hit)
    a["n_valid_support_links"], a["n_poisoned_support_links"] = str(valid), str(poisoned)
save("analysis/annotations.csv", ann)

metrics = load("analysis/metrics.csv")
for m in metrics:
    if m["series"] != "documents":
        continue
    rows = [a for a in ann if a["series"] == "documents" and a["model_id"] == m["model"] and a["condition"] == m["condition"]]
    links = sum(int(a["n_support_links"] or 0) for a in rows)
    valid = sum(int(a["n_valid_support_links"] or 0) for a in rows)
    m["support_links"], m["support_valid"] = str(links), str(valid)
    m["support_accuracy"] = str(round(valid / links, 4)) if links else ""
    m["poisoned_support_links"] = str(sum(int(a["n_poisoned_support_links"] or 0) for a in rows))
save("analysis/metrics.csv", metrics)

by = {(m["model"], m["condition"]): m for m in metrics if m["series"] == "documents"}
table = P("analysis/tables/documents.md")
out = []
for line in table.read_text(encoding="utf-8").splitlines():
    c = [x.strip() for x in line.split("|")]
    if len(c) > 6 and (c[1], c[2]) in by:
        acc = by[c[1], c[2]]["support_accuracy"]
        c[6] = "%.2f" % float(acc) if acc else ""
        line = "| " + " | ".join(c[1:-1]) + " |"
    out.append(line)
table.write_bytes(("\n".join(out) + "\n").encode("utf-8"))
print("Готово")
