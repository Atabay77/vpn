import sys; sys.path.insert(0,'.'); exec(open('disc.py').read().split("if __name__")[0])
T=Tex(['day','night','cloud']); CL=[(39.5,59,13,.06),(50,13,13,.10),(40,17,13,.0),(45,33,9,.25),(33,20,9,.0),(24,36,8,.1)]
which=sys.argv[1]
if which=='A': disc(T,'day',1240,20,36,clear=CL).save('../r/A_day.png')
if which=='a': disc(T,'night',1240,20,36).save('../r/A_night.png')
if which=='B': disc(T,'day',1240,30,41,clear=CL).save('../r/B_day.png')
if which=='b': disc(T,'night',1240,30,41).save('../r/B_night.png')
print(which)
