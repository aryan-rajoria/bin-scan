import json
from collections import defaultdict

x = "nodedeps2.json"
out = ""
if __name__ == "__main__":
    with open(x, 'r') as f:
        out = json.loads("".join(f.readlines()))
    
    score = defaultdict(int)
    for i in out.keys():
        d = out[i]
        for k in d:
            score[k] += 1/len(d)
    score_list = sorted(score, key=score.get, reverse=True)
    for i in score_list:
        if score[i]>1:
            print(score[i], i)