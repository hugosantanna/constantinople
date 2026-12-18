"""Third-person playback through doorways and stairs, with sharp reversals."""
from pathlib import Path
import json

def routes(root):
    def part(name):
        return json.loads((root/(name+'.json')).read_text('utf-8-sig'))['stops']
    film=part('WalkFilm')
    home=part('HomeCheck')
    stops=[]
    for i in (0,1,2,1,0,1,2,3,4,5,6,7,8):
        mark=list(film[i])
        mark[0]='Mese'+str(len(stops))
        mark[4]=-.75
        mark[5]+=(180. if len(stops) in (3,4) else 0.)
        mark[6]=.0 if len(stops) in (1,2,3,5,6,8,9,10,11) else .84
        mark[7]=not stops
        mark[9]=62.
        stops.append(mark)
    for j in range(1,17):
        mark=list(home[j])
        mark[0]=mark[0].split('_')[-1]
        mark[6]=.48 if j in (1,3,10,14,16) else .03
        mark[7]=(j==1)
        stops.append(mark[:9]+[68.])
    (root/'AvatarRun.json').write_text(json.dumps({'stops':stops},indent=1)+'\n','utf-8')
if __name__=='__main__':routes(Path(__file__).resolve().parents[1]/'Saved'/'DistrictReview')
