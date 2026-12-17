import argparse,json
def score(items):
    output=[]
    for x in items:
        values=[x[k] for k in ('likelihood','impact','residual_likelihood','residual_impact')]
        if any(not isinstance(v,int) or not 1<=v<=5 for v in values):raise ValueError('Scores must be integers 1–5')
        output.append(dict(x,inherent=values[0]*values[1],residual=values[2]*values[3]))
    return sorted(output,key=lambda x:-x['residual'])
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('file');a=p.parse_args();print(json.dumps(score(json.load(open(a.file))),indent=2))
