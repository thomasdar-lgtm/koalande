import subprocess,time,re,os
os.makedirs('rapport',exist_ok=True);R=open('rapport/rapport.txt','w');n=[0,0]
def a(*c,t=120): return subprocess.run(['adb',*c],capture_output=True,text=True,timeout=t).stdout
def dit(*x): print(*x,flush=True);print(*x,file=R,flush=True)
def ok(t,c,d=''): n[not c]+=1;dit('ok ' if c else 'ERREUR',t,'' if c else d)
def log(): return [l.split('KOA ',1)[1].split('", source')[0] for l in a('logcat','-d').splitlines() if 'KOA ' in l and 'CONSOLE' in l]
def lance(): a('logcat','-c');a('shell','am','start','-n','com.koala.barthes/.MainActivity')
def attends(mot,s=90):
    for _ in range(s):
        l=log()
        if any(mot in x for x in l): return l
        time.sleep(1)
    return log()
def photo(k): open(f'rapport/{k}.png','wb').write(subprocess.run(['adb','exec-out','screencap','-p'],capture_output=True).stdout)
def reseau(o): a('shell','svc','wifi','enable' if o else 'disable');a('shell','svc','data','enable' if o else 'disable');time.sleep(12 if o else 4)
dit(a('install','vieux.apk'));lance();l=attends('image');ok("ancienne version",any('page 1.7.2 ouvertures 0' in x for x in l),l);time.sleep(3);a('shell','am','force-stop','com.koala.barthes')
dit(a('install','-r','neuf.apk'));reseau(0);lance();l=attends('horsligne');ok('partie gardée par-dessus l\'ancienne',any('page 1.8.0 ouvertures 1' in x for x in l),l);ok('hors ligne : le jeu s\'ouvre et le dit',any("horsligne" in x for x in l),l);photo('1_horsligne')
reseau(1);l=attends('page 1.8.1',150);dit(*l,sep='\n  ');ok('mise à jour installée et relancée',any('page 1.8.1 ouvertures 2 image 77' in x for x in l),l);ok('note intacte',any("L'été & <ça>" in x for x in l),l);l=attends('"ajour"',40);ok('à jour ensuite',any('"ajour"' in x for x in l),l);ok('la page reste coupée d\'internet',any('reseau ferme' in x for x in l) and not any('OUVERT' in x for x in l),l);photo('2_apres')
a('shell','am','force-stop','com.koala.barthes');reseau(0);lance();l=attends('horsligne');ok('gardée après fermeture, sans réseau',any('page 1.8.1 ouvertures 3 image 77' in x for x in l),l);photo('3_relance')
e=a('logcat','-d','-b','crash');ok('aucun plantage','com.koala.barthes' not in e,e[:1500]);dit(n[0],'ok,',n[1],'erreurs')
