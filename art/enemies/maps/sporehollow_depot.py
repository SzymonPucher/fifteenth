"""Sporehollow Depot. Everything here has tenants."""
from math import cos as mcos, radians, sin as msin
from carving import CarvedRig, eyes, mouth
from enemies import sin, cos, swing, INK
from bodies import quadruped, hop, flap, bob

B, O, S = 'body', (0, 0, 0), (-1, 1)
W, R, G, L = '#fff0cc', '#ec3831', '#408339', '#acda42'
D, T, A, Y = '#552e22', '#a4562d', '#edac62', '#ffbb21'
F, SIDE = (0, 90, 0), (90, 0, 0)
ENEMIES = {}


def enemy(fn):
    name = fn.__name__
    ENEMIES[name] = (fn, 128, 1.0 if name in ('moss_tot', 'hive_bee') else 1.6,
                     name not in ('hive_bee', 'sofa_moth'))
    return fn


def model(z, x=.32, y=.28, pivot=False):
    r = CarvedRig()
    r.shadow(x, y)
    r.bone(B, r.bone('lean') if pivot else 'root', loc=(0, 0, z))
    return r


def pair(r, name, x, y, z, parent=B):
    return [r.bone(name+str(s), parent, (x, y*s, z)) for s in S]


def steps(r, y, color, size=.11, x=0):
    feet = pair(r, 'foot', x, y, size*.68, 'root')
    for f in feet:
        r.ball(f, (.025, 0, 0), (1.3*size, size, size*.68), color)
        r.cone(f, O, (0, 0, size*1.9), size*.55, size*.73, color)

    def walk(p, k):
        for s, f in zip(S, feet):
            h = max(0, s*cos(p))
            r.pose(f, (0, -18*h, s*9), (size*s*sin(p), 0, size*.8*h))
        heavy(r, p, k)
    return walk


def heavy(r, p, k, pitch=9):
    h = .07*cos(2*p)
    r.pose(B, (5*cos(p), pitch*k, 4*sin(p)), (.06*k, -.035*cos(p), .032*cos(2*p)),
           (1-h/2, 1-h/2, 1+h))


def mushroom(r, b, x, y, z, a, color=R):
    r.cone(b, (x,y,z), (x,y,z+a), a*.45, a*.29, W)
    r.fluted(b, [(a*.92,0),(a,.24*a),(.61*a,.78*a),(.26*a,.87*a)], color, (x,y,z+.84*a))
    for i in range(3):
        r.ball(b, (x+.62*a*cos(i/3), y+.62*a*sin(i/3), z+1.54*a), a*.185, W, outline=False)


def sprouts(r, b, x, y, z, a):
    for i in range(5):
        r.cone(b, (x,y,z), (x+a*cos(i/5),y+a*sin(i/5),z+a*(1+i%2)), .4*a, 0, L if i%2 else G)


@enemy
def acorn_squire():
    r = model(.55)
    walk = steps(r, .155, D)
    r.fluted(B, [(.05,-.36),(.24,-.26),(.315,-.08),(.32,.18),(.22,.26)], '#da8136')
    r.fluted(B, [(.37,.105),(.38,.19),(.29,.32),(.12,.38)], D)
    r.path(B, [(0,0,.33),(-.04,0,.46),(-.14,0,.51)], .057,.031,T)
    for i in range(12):
        r.ball(B, (.31*cos(i/12),.31*sin(i/12),.21), (.078,.078,.084), T, outline=False)
    eyes(r,B,.308,.112,.021,.074)
    mouth(r,B,(.314,0,-.104),.05,.026)
    cape = r.bone('leaf',B,(-.26,0,.16))
    for i in range(3):
        r.rag(cape, (-.095*i,0,-.13-.155*i), (.076,.31-.048*i,.17), G,(0,30,0))
    arms = pair(r,'arm',0,.28,-.04)
    for b in arms:
        r.limb(b,O,(.205,0,-.072),.045,.074,D)
    b = arms[0]
    r.limb(b,(.18,0,-.19),(.31,0,.29),.032,.04,A)
    r.ball(b,(.35,0,.37),(.12,.059,.17),A,(0,15,0))
    r.ball(b,(.35,-.049,.37),(.081,.022,.121),T,(0,15,0),outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        walk(p,k)
        r.pose(b,(26,17+60*k+9*sin(p),-15))
        r.pose(arms[1],(0,-24*sin(p),0))
        r.pose(cape,(0,14*cos(p-.1)-16*k,0))
    return r, r.animate(pose, .9, -11)


@enemy
def moss_tot():
    r = model(.265,.18,.16,pivot=True)
    walk = steps(r,.1,'#85858a',.074)
    r.fur(B,O,(.191,.206,.18),G)
    for i in range(9):
        x,y = .142*cos(i/9),.164*sin(i/9)
        r.ball(B,(x,y,.046),(.094,.091,.119+.036*(i%2)),L if i%3 else '#6faf28',outline=False)
    eyes(r,B,.225,.083,.01,.054,INK,None)
    for s in S:
        r.ball(B,(.266,.088*s,.031),.014,W,outline=False)
    sprouts(r,B,-.08,0,.13,.083)
    hat = r.bone('hat',B,(.04,0,.133))
    mushroom(r,hat,0,0,0,.118)

    def pose(p, attack):
        k = swing(p) if attack else 0
        walk(p,k)
        r.pose(hat,(9*sin(p)*(1-abs(k)),11*k,0),(0,0,.015*sin(2*p-.2)*(1-abs(k))),1+.12*max(0,k))
        r.pose('lean',(0,42*max(0,k)-19*max(0,-k),0),(.07*max(0,k),0,.03*max(0,-k)))
    return r, r.animate(pose, .79, -16)


def frog(r, b, c):
    r.scales(b,(0,0,.21),(.31,.36,.19),c)
    r.ball(b,(.125,0,.316),(.3,.4,.132),c)
    r.ball(b,(.216,0,.238),(.211,.319,.069),W)
    mouth(r,b,(.393,0,.27),.185,.018)
    for s in S:
        r.ball(b,(-.14,.32*s,.148),(.203,.129,.15),c)
        r.ball(b,(.22,.273*s,.067),(.163,.093,.063),c)
        r.ball(b,(.21,s*.237,.389),.106,c)
        for i in range(3):
            r.ball(b,(-.25+i*.098,.34*s,.27+.026*i),.037,L,outline=False)
    eyes(r,b,.289,.24,.41,.068,Y)


@enemy
def totem_solo():
    r = model(0,.39,.39)
    frog(r,B,G)
    for s in S:
        for i,c in enumerate((R,W,R)):
            r.ball(B,(.07-i*.069,s*.383,.32),(.035,.025,.089),c,(0,22,0),outline=False)
    r.box(B,(.079,0,.438),(.34,.306,.05),R,bevel=.024)
    r.box(B,(.079,0,.466),(.32,.091,.014),W,outline=False)
    tongue = r.bone('tongue',B,(.365,0,.27))
    r.limb(tongue,O,(.48,0,0),.038,.075,'#ff6384')

    def pose(p, attack):
        k = swing(p) if attack else 0
        hop(r,B,p,.115,.06*k)
        r.pose(tongue,(0,19*k,13*sin(p)),scale=max(.01,k))
    return r, r.animate(pose, 1.04, -14)


@enemy
def puffball_sumo():
    r = model(.546,.405,.38)
    walk = steps(r,.255,A,.154)
    gut = r.bone('gut',B)
    r.pleats(gut,[(.24,-.34),(.416,-.21),(.456,-.033),(.395,.181),(.25,.36),(.13,.41)],W)
    r.ring(gut,(0,0,-.185),.422,.043,T)
    for i in range(22):
        r.ball(gut,(.442*cos(i/22),.442*sin(i/22),-.185),.048,A,outline=False)
    r.box(gut,(.445,0,-.26),(.057,.164,.19),R)
    eyes(r,gut,.412,.101,.122,.035,INK,None)
    r.path(gut,[(.446,-.06,.023),(.455,0,.051),(.446,.06,.023)],.014,.014,INK,outline=False)
    sprouts(r,gut,0,0,.39,.114)
    r.ring(gut,(0,0,.427),.054,.02,R)
    arms = pair(r,'arm',.04,.341,.13)
    for b in arms:
        r.limb(b,O,(.265,0,-.148),.122,.094,W)
        r.ball(b,(.292,0,-.129),(.069,.114,.135),A)
    dust = r.bone('dust',B,(-.31,0,.13))
    for i in range(8):
        r.ball(dust,(-.15*abs(sin(i/8)),.28*cos(i/8),.05*i),.021+i%3*.009,Y,outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        walk(p,k)
        r.pose(gut,(5*sin(p),-11*k,0),(.116*k,0,.041*sin(2*p-.16)))
        for s,b in zip(S,arms):
            r.pose(b,(0,-39*k+s*13*sin(p),-s*14*k),(.23*k,0,0))
        r.pose(dust,loc=(-.06*sin(p),0,.085*cos(p)),scale=.8+.24*sin(2*p))
    return r, r.animate(pose, 1.43, -6)


@enemy
def hive_bee():
    r = model(.65,.142,.118,pivot=True)
    r.fur(B,O,(.243,.166,.17),INK)
    for x in (-.123,.015):
        r.ball(B,(x,0,0),(.069,.176-abs(x)*.21,.184-abs(x)*.21),'#ff931c')
    r.cone(B,(-.174,0,0),(-.409,0,-.092),.095,0,W)
    r.mane(B,(.148,0,.016),.16,Y)
    eyes(r,B,.267,.076,.033,.059)
    wings = pair(r,'wing',-.01,.064,.125)
    for s,b in zip(S,wings):
        r.ball(b,(-.053,s*.125,0),(.093,.156,.033),'#c4faff',alpha=.8)
        r.limb(B,(.31,s*.026,.079),(.274,s*.135,.135),.021,.025,INK)
        for i in range(3):
            r.ball(B,(.104-i*.087,s*.113,-.132),(.029,.033,.058),INK,(0,28,0))

    def pose(p, attack):
        bob(r,B,p,.038)
        flap(r,wings,p,48,21)
        r.pose('lean',(0,0,8*sin(p)))
    return r, r.animate(pose, .72, 8)



@enemy
def toadstool_toad():
    r = model(0,.41,.42)
    frog(r,B,'#984cb9')
    load = r.bone('dining',B,(-.083,0,.37))
    mushroom(r,load,0,0,0,.235)
    for s in S:
        mushroom(r,load,0,s*.286,-.05,.11)
        r.box(load,(0,s*.382,.249),(.221,.063,.287),R,bevel=.031)
        r.ball(load,(0,s*.414,.29),.048,W,outline=False)
    throat = r.bone('throat',B,(.302,0,.181))
    r.ball(throat,O,(.173,.224,.146),'#c483d6')
    shot = r.bone('spores',B,(.435,0,.262))
    r.ball(shot,O,.11,L)
    for i in range(7):
        r.ball(shot,(-.025*i,.132*cos(i/7),.135*sin(i/7)),.032,L)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hop(r,B,p,.087,.032*k)
        r.pose(load,(7*sin(p),-12*sin(p-.1),0))
        r.pose(throat,scale=.99+.12*cos(p)-.38*k)
        r.pose(shot,loc=(.096+.28*max(k,0),0,.087+.05*sin(p)),scale=.34+.14*sin(p)+.71*max(0,k))
    return r, r.animate(pose, 1.22, -14)


@enemy
def pinecone_pangolin():
    r = model(.34,.45,.253)
    trot = quadruped(r,B,.224,.146,.34,.086,T,D)
    r.scales(B,O,(.392,.228,.234),D)
    scales = []
    for i in range(5):
        h = .157-.022*(i-2)**2
        b = r.bone('row'+str(i),B,(.292-.141*i,0,h))
        scales.append(b)
        for j in range(-2,3):
            r.ball(b,(-.081,.115*j,.083-.048*j*j),(.172,.103,.071),
                   (T,'#c87c39',A)[(i+j)%3],(-34*j,26,0))
    head = r.bone('sniff',B,(.282,0,.015))
    r.cone(head,O,(.321,0,-.165),.157,.054,A)
    r.ball(head,(.324,0,-.166),.055,INK)
    eyes(r,head,.094,.103,.013,.046)
    tail = r.bone('curl',B,(-.31,0,0))
    r.tendril(tail,[O,(-.203,0,-.068),(-.324,0,.054),(-.316,0,.246),(-.21,0,.294)],.116,.038,T)
    sprouts(r,tail,-.21,0,.293,.101)

    def pose(p, attack):
        k = swing(p) if attack else 0
        # Curls up into a cone as round as it goes, and only then rolls.
        c = min(1,p/.2,(1-p)/.2) if attack else 0
        trot(p,30*(1-c))
        heavy(r,p,0,0)
        if attack:
            u = min(1,max(0,(p-.18)/.64))
            r.pose(B,(0,360*(u-sin(u)/6.283),0),(.13*max(0,k)-.1*max(0,-k),0,.03*c),(1-.3*c,1+.08*c,1+.16*c))
            for e in S:
                for s in S:
                    r.pose(f'leg{e}_{s}',scale=(1-.4*c,1-.4*c,1-.75*c))
        for i,b in enumerate(scales):
            r.pose(b,(0,18*sin(p-i*.135)*(1-c)-14*c,0))
        r.pose(head,(0,11*sin(2*p)*(1-c)+116*c,0),(-.03*c,0,-.02*c),1-.25*c)
        r.pose(tail,(0,14*cos(p)*(1-c)-112*c,12*sin(p)*(1-c)),scale=1-.25*c)
    return r, r.animate(pose, 1.2, 13)


@enemy
def bathtub_procession():
    r = model(.308,.49,.312)
    tub = r.bone('bath',B)
    r.bind(tub,O,(.93,.529,.201),'#d0e7e0',bevel=.095)
    r.boards(tub,(0,0,.127),(1.074,.607,.263),W,bevel=.116)
    r.box(tub,(0,0,.239),(1.129,.66,.095),'#ffffff',bevel=.046)
    water = r.bone('swamp',tub,(0,0,.285))
    r.ball(water,O,(.505,.279,.044),'#73b638')
    r.ball(water,(.088,0,.087),(.214,.133,.125),Y)
    r.ball(water,(.238,0,.209),.119,Y)
    r.ball(water,(.361,0,.191),(.073,.092,.032),'#ff7014')
    eyes(r,water,.304,.083,.237,.024,INK,None)
    r.cone(water,(.23,0,.302),(.176,0,.378),.031,.02,G)
    crew = []
    wave = r.bone('wave',water,(.36,0,.02))
    r.path(wave,[(-.12,0,-.02),(.02,0,.17),(.17,0,.2),(.27,0,.06)],.13,.06,'#a6e04a')
    for y in (-.17,0,.17):
        r.ball(wave,(.27,y,.08),.07,'#e4ffb0',outline=False)
        r.ball(wave,(.1,y,.2),.08,'#a6e04a')
    for i in range(3):
        for s in S:
            b = r.bone('porter'+str(i)+str(s),'root',(.35*(1-i),s*.25,.151))
            crew.append((b,i,s))
            r.shell(b,O,(.135,.121,.121),G)
            r.ball(b,(0,s*.03,.062),(.121,.112,.088),L)
            r.ball(b,(.018,0,-.108),(.098,.086,.049),INK)
            for x in (-.049,.049):
                r.ball(b,(x+.035,s*.113,.008),.027,INK,outline=False)
            if i != 1:
                r.limb(tub,(.447*(1-i),s*.218,.048),(.51*(1-i),s*.27,-.109),.041,.056,A)

    def pose(p, attack):
        k = swing(p) if attack else 0
        heavy(r,p,0)
        for b,i,s in crew:
            q = p+i/3+s*.25
            hit,back = max(0,k),max(0,-k)
            duck = hit if i==0 else 0
            r.pose(b,(0,0,0),(.051*sin(q)*(1-hit)+.05*duck,s*.07*duck,.045*max(0,cos(q))*(1-hit)-.05*duck),(1+.12*duck,1+.12*duck,1-.32*duck))
        r.pose(wave,scale=max(.01,1.1*hit))
        r.pose(tub,(0,14*hit-10*back+4*sin(p)*(1-abs(k)),0),(.03*hit,0,.036+.05*back+.03*hit))
        r.pose(water,(4*sin(p-.16),-6*cos(p)-9*k,0))
    return r, r.animate(pose, 1.15, 7)


@enemy
def sofa_moth():
    r = model(.72,.238,.166)
    wings = pair(r,'wing',0,.073,0)
    rose, plum = '#dd8f85','#803457'
    r.bind(B,O,(.596,.252,.248),plum,bevel=.108)
    eyes(r,B,.278,.081,.064,.067)
    for b,s in zip(wings,S):
        for x,y,a in ((.05,.305,.301),(-.206,.216,.178)):
            r.rag(b,(x,s*y,0),(a*.73,a,.058),rose,(0,0,-s*19))
            for i in range(5):
                r.ball(b,(x+a*.406*cos(i/5),s*y+a*.408*sin(i/5),.05),
                       (a*.17,a*.183,.021),W,outline=False)
            r.ball(b,(x,y*s,.065),.047,Y)
        for i in range(4):
            x = -.312+.147*i
            y = s*(.321+.091*i)
            r.limb(b,(x,y,0),(x-.036,y,-.132),.017,.034,A)
        r.limb(B,(.216,s*.059,.082),(.38,s*.24,.268),.024,.016,D)
        for i in range(4):
            r.ball(B,(.281+.031*i,s*(.13+.037*i),.161+.04*i),(.084,.029,.031),A,(0,-22,-s*26))

    def pose(p, attack):
        bob(r,B,p)
        flap(r,wings,p,34,11)
    return r, r.animate(pose, .93, -5)


def roots(r, feet):
    for f in feet:
        for i in range(-1,2):
            r.cone(f,(0,0,.148),(.183-.06*i*i,i*.121,-.055),.067,.017,T)


@enemy
def hanging_sloth():
    r = model(.46,.382,.246)
    walk = steps(r,.132,T,.107,-.281)
    roots(r,['foot-1','foot1'])
    r.tendril(B,[(-.29,0,-.319),(-.375,0,.029),(-.306,0,.422),(.413,0,.475)],.122,.05,T)
    for x in (-.32,.37):
        r.ball(B,(x,0,.503),(.185,.191,.103),G)
        sprouts(r,B,x,0,.534,.106)
    swingseat = r.bone('sloth',B,(.027,0,.441))
    r.ball(swingseat,(-.053,0,-.288),(.272,.178,.182),'#81703b')
    for s in S:
        r.limb(swingseat,(-.166,s*.106,-.26),(-.181,s*.051,0),.074,.052,A)
        r.ball(swingseat,(-.18,s*.044,.045),.055,W)
    arms = pair(r,'arm',.109,.141,-.287,swingseat)
    for b in arms:
        r.limb(b,O,(.099,0,.299),.082,.054,'#897044')
        r.cone(b,(.099,0,.29),(.166,0,.34),.043,.009,W)
    head = r.bone('yawn',swingseat,(.204,0,-.385))
    r.mane(head,O,(.181,.218,.2),A)
    for s in S:
        r.ball(head,(.132,s*.109,0),(.059,.103,.064),D,(s*23,0,0))
    eyes(r,head,.181,.091,.002,.025,W,None)
    r.ball(head,(.186,0,.043),.038,INK)
    jaw = r.bone('jaw',head,(.166,0,-.067))
    mouth(r,jaw,O,.066,.062)
    sprouts(r,swingseat,-.112,-.121,-.271,.092)

    def pose(p, attack):
        k = swing(p) if attack else 0
        walk(p,0)
        r.pose(swingseat,(0,19*sin(p)-12*k,0))
        r.pose(head,(0,12*cos(p),0))
        r.pose(jaw,scale=(1,1,.65+.52*sin(p)))
        r.pose(arms[0],(0,113*max(k,0)+27*k if attack else 7*sin(p),0))
    return r, r.animate(pose, 1.1, -11)



@enemy
def umbrella_fungus():
    r = model(.467,.259,.215)
    walk = steps(r,.107,T,.083)
    roots(r,['foot-1','foot1'])
    stem = r.bone('stem',B,(0,0,-.327))
    r.fluted(stem,[(.142,-.327),(.079,-.139),(.108,.047),(.067,.277),(.139,.399)],W,(0,0,.327))
    eyes(r,B,.092,.057,.003,.045,INK,None)
    mouth(r,B,(.098,0,-.071),.031,.034)
    cap = r.bone('parasol',B,(0,0,.397))
    r.fluted(cap,[(.568,-.092),(.546,.043),(.423,.211),(.218,.293),(.074,.312)],'#ff7516')
    r.ball(cap,(0,0,-.064),(.557,.56,.091),A)
    threads = []
    for i in range(16):
        t = i/16
        x,y = cos(t),sin(t)
        r.ball(cap,(.457*x,.457*y,-.076),(.124,.093,.083),W,(0,12,360*t))
        if i%2:
            b = r.bone('filament'+str(i),cap,(.503*x,.503*y,-.108))
            threads.append(b)
            h = -.162-.112*abs(y)
            r.cone(b,O,(0,0,h),.014,.01,Y,outline=False)
            r.ball(b,(0,0,h),(.029,.029,.048),'#ffed76',glow=1.6)
    for i in range(7):
        r.ball(cap,(.36*cos(i/7),.36*sin(i/7),.224),.053,W,outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        walk(p,k)
        a = .095*sin(p-.1)+.14*k
        r.pose(stem,scale=(1,1,1-.56*max(0,k)))
        r.pose(cap,(0,12*k,0),(0,0,-.38*max(0,k)+.043*cos(p)),(1+a,1+a,1-2*a))
        for i,b in enumerate(threads):
            r.pose(b,(12*cos(p+i/8),17*sin(p-.16)-21*k,0))
    return r, r.animate(pose, .77, -8)


def rings(r,b,loc,a,rot=O):
    for i in range(1,4):
        r.ring(b,loc,a*i*.257,.011,T,rot,outline=False)


@enemy
def log_croc():
    r = model(.253,.506,.218)
    trot = quadruped(r,B,.253,.194,.253,.084,G,'#87a338')
    r.capped(B,(-.491,0,0),(.226,0,0),.244,.216,T)
    r.cone(B,(-.495,0,0),(-.512,0,0),.215,.214,A)
    rings(r,B,(-.516,0,0),.238,F)
    r.ball(B,(-.52,0,0),(.014,.093,.092),D)
    for i in range(10):
        y,z = .213*cos(i/10),.213*sin(i/10)
        r.limb(B,(-.463,y,z),(.181,y,z),.041,.033,G if z>.1 else D)
    r.scales(B,(.225,0,.031),(.191,.237,.189),G)
    jaw = r.bone('snap',B,(.242,0,.021))
    for s in S:
        b = jaw if s==1 else B
        r.boards(b,(.203 if s==1 else .445,0,.079*s),(.428,.351,.117),G,bevel=.054)
        for t in S:
            for i in range(4):
                x = .102+.089*i+(.28 if s<0 else 0)
                r.cone(b,(x,.167*t,.053*s),(x+.018,.171*t,-.052*s),.029,.004,A)
    eyes(r,jaw,.078,.164,.174,.071,Y)
    for s in S:
        r.ball(jaw,(.361,s*.086,.141),(.044,.031,.023),INK)
    nest = r.bone('nest',B,(-.261,0,.221))
    for i in range(3):
        r.ring(nest,(0,0,i*.041),.109+i*.024,.036,A if i%2 else T,(5*i,0,0))
    for s in S:
        r.ball(nest,(0,s*.061,.119),(.056,.057,.082),'#a6efec')
    mushroom(r,B,-.029,-.102,.182,.098)
    mushroom(r,B,.037,.089,.187,.072)

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p)
        heavy(r,p,k,4)
        r.pose(jaw,(0,-9+7*cos(p)+min(0,k)*41+7*max(0,k),0))
        r.pose(nest,(11*sin(p-.1),9*cos(2*p),0))
    return r, r.animate(pose, 1.26, 16)


def tower(count):
    r = model(0,.39,.374)
    base = r.bone('painted',B)
    frog(r,base,G)
    r.pose(base,scale=.84 if count==3 else 1)
    for s in S:
        for i,c in enumerate((R,W,R)):
            r.ball(base,(.07-i*.069,s*.383,.32),(.035,.025,.089),c,(0,22,0),outline=False)
    b = r.bone('boss',B,(0,0,.41 if count==3 else .44))
    r.fur(b,(0,0,.178),(.173,.21,.233),'#59505a')
    r.mane(b,(.053,0,.366),(.209,.249,.177),W)
    r.cone(b,(.147,0,.357),(.338,0,.302),.136,.055,W)
    r.ball(b,(.334,0,.31),(.054,.078,.049),INK)
    fists = pair(r,'punch',.058,.175,.235,b)
    tongue = r.bone('tongue',base,(.365,0,.27))
    r.limb(tongue,O,(.42,0,0),.04,.08,'#ff6384')
    for s,f in zip(S,fists):
        r.ball(b,(-.02,s*.195,.469),.086,INK)
        r.ball(b,(.15,s*.145,.386),(.121,.096,.086),INK,(0,24,s*-26))
        r.limb(b,(.152,s*.192,.323),(.103,s*.224,.352),.02,.022,R,outline=False)
        r.limb(f,O,(.147,-s*.235,s*.039),.072,.063,INK)
        r.ball(f,(.15,-s*.132,s*.029),.053,R,outline=False)
    eyes(r,b,.248,.14,.394,.033,Y,None)
    r.box(b,(.174,0,.496),(.114,.077,.034),R,(0,29,0))
    if count==3:
        owl = r.bone('owl',b,(0,0,.512))
        r.plume(owl,(0,0,.146),(.156,.207,.168),R)
        wings = pair(r,'fan',0,.148,.154,owl)
        for s,w in zip(S,wings):
            r.cone(owl,(0,s*.124,.203),(-.029,s*.211,.347),.079,0,D)
            r.ball(owl,(.121,s*.097,.177),.108,W)
            for i,c in enumerate((D,R,W,R)):
                r.ball(w,(0,s*(.13+.037*i),-.083+.06*i),(.061,.191,.051),c,(s*14,0,0))
        eyes(r,owl,.19,.102,.181,.074,Y)
        r.cone(owl,(.184,0,.118),(.226,0,.035),.05,0,A)

    def pose(p, attack):
        k = swing(p) if attack else 0
        h = .066*cos(p*2)
        hit,back,still = max(0,k),max(0,-k),1-abs(k)
        r.pose(B,(6*sin(p)*still,5*k,0),(.05*k,0,.075*max(0,-cos(p))),(1-h,1-h,1+h))
        r.pose(b,(-12*sin(p-.081)*still,(8 if count==3 else 14)*k,0),scale=.81 if count==3 else 1)
        r.pose(tongue,(0,8*k,0),scale=max(.01,hit))
        for s,f in zip(S,fists):
            r.pose(f,(0,14*k,s*(58*hit-20*back)),(.2*hit-.05*back,s*.05*hit,.028*k),1+.15*hit)
        if count==3:
            r.pose(owl,(15*sin(p-.162)*still,9*hit-12*back,0),(.12*hit-.05*back,0,.03*abs(k)))
            flap(r,wings,p,21*still,38*back-30*hit)
    return r, r.animate(pose, 1.2, -14)


@enemy
def totem_duo():
    return tower(2)


@enemy
def truffle_boar():
    r = model(.34,.476,.32)
    coat = '#9a5a4a'
    trot = quadruped(r,B,.216,.19,.34,.108,coat,D)
    r.fur(B,(-.131,0,.04),(.44,.35,.36),coat)
    for i in range(6):
        x = -.395+i*.096
        r.cone(B,(x,0,.26),(x-.092,0,.42+.091*sin(i/11)),.1,.008,'#e09c58')
    head = r.bone('doze',B,(.169,0,.061))
    r.mane(head,O,(.275,.31,.285),coat)
    r.muzzle(head,(.214,0,-.043),(.115,.175,.12),'#eb947b')
    eyes(r,head,.185,.2,.09,.066,Y)
    for s in S:
        r.horn(head,(0,s*.166,.144),(-.137,s*.325,.248),.123,0,T)
        r.tendril(head,[(.127,s*.224,-.124),(.27,s*.335,-.121),(.43,s*.311,.153)],.073,.012,W)
        r.ball(head,(.264,s*.07,.032),.041,D)
    ball = r.bone('truffle',head,(.4,0,-.126))
    r.crag(ball,O,(.24,.324,.264),'#3f344d')
    for i in range(21):
        z = (i-10)/11
        a = (1-z*z)**.5
        r.ball(ball,(.207*a*cos(i*.382),.278*a*sin(i*.382),.218*z),.084,
               '#5c4a6e' if i%3 else '#c39c74',outline=False)

    def pose(p, attack):
        k = swing(p) if attack else 0
        hit,back,still = max(0,k),max(0,-k),1-abs(k)
        trot(p,34)
        heavy(r,p,0)
        if attack:
            r.pose(B,(5*cos(p)*still,9*hit-8*back,4*sin(p)*still),(-.02*hit-.12*back,0,.032*cos(2*p)*still))
        r.pose(head,(0,7*cos(2*p)*still-16*back+4*hit,0),(.08*hit-.05*back,0,0))
        r.pose(ball,(0,17*sin(p-.18)*still-30*back+75*hit,0),(.08*hit,0,.023*sin(p*2)*still-.03*hit))
    return r, r.animate(pose, 1.34, 10)



@enemy
def exchange_oak():
    r = model(.46,.341,.31)
    walk = steps(r,.148,T,.116)
    bark = '#c07a45'
    roots(r,['foot-1','foot1'])
    r.fluted(B,[(.284,-.299),(.194,-.163),(.232,.111),(.174,.399)],bark,n=9)
    eyes(r,B,.203,.112,.129,.071,Y,INK,1.2)
    r.capped(B,(.176,0,-.076),(.259,0,-.076),.168,.168,INK)
    r.ring(B,(.266,0,-.076),.118,.056,W,F)
    r.ball(B,(.29,0,-.076),(.03,.05,.05),R,outline=False)
    for i in range(9):
        r.ball(B,(.325,.118*cos(i/9),-.076+.118*sin(i/9)),.024,INK,outline=False)
    phones = pair(r,'phone',.01,.463,.415)
    for s,b in zip(S,phones):
        r.tendril(B,[(0,0,.104),(-.057,s*.292,.226),(.01,s*.463,.416)],.113,.055,bark)
        r.plume(B,(-.041,s*.341,.462),(.182,.208,.114),G)
        r.limb(B,(.249,s*.047,.207),(.134,s*.194,.236),.041,.051,D)
        for i in range(7):
            r.ring(b,(0,0,-.039*i),.045,.018,'#787d96',(18,0,0),outline=False)
        r.tendril(b,[(.188,0,-.378),(.12,0,-.296),(-.12,0,-.296),(-.188,0,-.378)],.058,.058,'#474c63',metal=.4)
        for t in S:
            r.cone(b,(t*.164,0,-.334),(t*.194,0,-.446),.075,.108,'#474c63',metal=.4)
            r.ring(b,(t*.194,0,-.439),.086,.024,W)
        r.path(B,[(0,s*.175,-.159),(.061,s*.279,-.366),(.231,s*.244,-.375)],.024,.021,INK)
        r.bind(B,(.231,s*.244,-.375),(.086,.08,.066),INK)
        for t in S:
            r.cone(B,(.264,s*.244+.019*t,-.375),(.319,s*.244+.019*t,-.375),.008,.008,Y)
    for i in range(3):
        r.plume(B,(-.042,.125*(i-1),.408+.082*(i%2)),(.196,.156,.148),L if i==1 else G)

    def pose(p, attack):
        k = swing(p) if attack else 0
        walk(p,k)
        for s,b in zip(S,phones):
            r.pose(b,(s*(12+9*cos(p)),s*26*sin(p-.1)-82*k,s*31*k))
    return r, r.animate(pose, 1.52, -10)


@enemy
def pickle_jar():
    r = model(.515,.315,.291,pivot=True)
    walk = steps(r,.167,'#ed446c',.125)
    for f in ('foot-1','foot1'):
        r.cone(f,(.062,0,0),(.201,0,-.072),.061,0,W)
        sprouts(r,f,0,0,.042,.076)
    r.fluted(B,[(.28,-.339),(.347,-.286),(.347,.266),(.289,.337),(.289,.4)],'#a5f7df',alpha=.105)
    for z in (-.299,.32):
        r.ring(B,(0,0,z),.313,.022,'#cdfffc')
    brine = r.bone('brine',B)
    r.cone(brine,(0,0,-.287),(0,0,.171),.305,.31,'#afdb3e',alpha=.136)
    r.ring(brine,(0,0,.171),.297,.017,L,outline=False)
    pickle = r.bone('pickle',B)
    r.path(pickle,[(-.044,0,-.157),(.047,0,-.025),(.046,0,.169)],.157,.159,'#6fa626')
    for i in range(12):
        r.ball(pickle,(.04+.136*cos(i/5),.136*sin(i/5),-.176+i*.033),.034,L,outline=False)
    eyes(r,pickle,.197,.103,.057,.082,W,INK,1.1)
    r.path(pickle,[(.21,-.092,-.104),(.235,0,-.053),(.21,.092,-.104)],.024,.024,INK)
    lid = r.bone('lid',B,(-.3,0,.31))
    r.fluted(lid,[(.364,.292),(.282,.401),(.201,.459),(.072,.473)],R,(.3,0,-.31))
    r.ring(lid,(.3,0,.053),.315,.026,W)
    for s in S:
        r.ring(lid,(.612,.064*s,.057),.063,.017,W,F)
        r.ball(B,(.182,.272*s,-.073),(.023,.026,.153),W,(0,-5,0),outline=False)
    drops = r.bone('splash',B,(.301,0,.304))
    for i in range(6):
        r.ball(drops,(.04+.1*(i%3),.17*cos(i/6),.1+.12*sin(i/6)-.07*(i%3)),.085-.012*(i%3),(L,'#dcff8a')[i%2],glow=.8,outline=False)
    r.path(drops,[(-.24,0,.0),(-.08,0,.13),(.12,0,.14),(.27,0,.0)],.1,.05,L)

    def pose(p, attack):
        k = swing(p) if attack else 0
        walk(p,k)
        hit,back,still = max(0,k),max(0,-k),1-abs(k)
        # Tips over its ankles, so that the jar stays on its two radishes.
        tip = 26*hit-14*back
        a = radians(tip)
        r.pose('lean',(0,tip,0),(-.14*msin(a),0,.14*(1-mcos(a))))
        if attack:
            r.pose(B,(5*cos(p)*still,0,4*sin(p)*still),(0,0,.032*cos(2*p)*still))
        r.pose(lid,(0,5*sin(2*p)*still-58*hit,0))
        r.pose(brine,(-5*cos(p),-7*k+4*sin(2*p),0))
        r.pose(pickle,(9*sin(p-.15),-11*k,0),(0,0,.029*sin(2*p)))
        r.pose(drops,loc=(.06*hit,0,.04*hit),scale=max(.001,k))
    return r, r.animate(pose, 1.1, -8)


@enemy
def hive_bear():
    r = model(.419,.373,.343)
    coat = '#502922'
    walk = steps(r,.195,coat,.153,-.078)
    r.fur(B,(-.096,0,.04),(.314,.334,.374),coat)
    r.mane(B,(-.263,0,.221),(.198,.287,.241),D)
    r.ball(B,(-.383,0,-.063),.095,T)
    arms = pair(r,'paw',.061,.246,.158)
    for s,b in zip(S,arms):
        r.limb(b,O,(.187,s*.072,-.292),.148,.134,coat)
        for i in range(3):
            r.cone(b,(.256,s*.075+.061*(i-1),-.329),(.364,s*.075+.061*(i-1),-.384),.032,.01,Y)
        r.ball(b,(.277,s*.072,-.295),(.063,.107,.079),Y,outline=False)
    hive = r.bone('skep',B,(.164,0,.187))
    for s in S:
        r.ball(hive,(-.107,s*.208,.264),.104,coat)
        r.ball(hive,(-.049,s*.222,.281),.059,A)
    for i,a in enumerate((.282,.313,.301,.268,.206,.112)):
        r.ball(hive,(0,0,.078*i),(a,a,.092),Y if i%2 else '#ee9017')
    r.ball(hive,(.287,0,.106),(.052,.109,.115),INK)
    for i in range(5):
        t = i*.103-.2
        r.ball(hive,(.246*cos(t),.246*sin(t),-.056),(.045,.049,.072+.059*(i%2)),Y)
    swarm = r.bone('swarm',hive,(0,0,.214))
    for i in range(3):
        x,y,z = .394*cos(i/3),.394*sin(i/3),.106*sin(i/3)
        r.ball(swarm,(x,y,z),(.068,.044,.046),INK)
        r.ball(swarm,(x,y,z),(.025,.05,.052),Y,outline=False)
        for s in S:
            r.ball(swarm,(x,y+.035*s,z+.051),(.028,.052,.02),W,(s*34,0,0))

    def pose(p, attack):
        k = swing(p) if attack else 0
        walk(p,k)
        r.pose(hive,(7*sin(p-.11),13*k,0),(0,0,.034*sin(2*p-.09)))
        r.pose(swarm,(0,12*sin(p),360*p))
        for s,b in zip(S,arms):
            r.pose(b,(s*14, -52+59*k if attack else s*19*sin(p),-s*13*k))
    return r, r.animate(pose, 1.45, -9)


@enemy
def caterpillar_sofa():
    r = model(.222,.52,.267)
    velvet, piping = '#20855e','#7ab84c'
    seats, shoes = [], []
    for i in range(5):
        b = r.bone('seat'+str(i),B,(.418-.209*i,0,0))
        seats.append(b)
        r.bind(b,O,(.242,.532,.209),velvet,bevel=.072)
        r.box(b,(0,0,.119),(.247,.494,.151),piping,bevel=.07)
        r.box(b,(0,.211,.218),(.244,.183,.431),velvet,(-11,0,0),bevel=.078)
        r.ball(b,(0,.141,.32),.036,Y)
        r.ball(b,(0,-.259,0),.029,A)
        if i in (0,4):
            r.cone(b,(0,-.257,.242),(0,.239,.242),.127,.124,velvet)
            r.ring(b,(0,-.265,.242),.082,.021,A,SIDE)
            r.ball(b,(0,-.269,.242),.038,Y)
        for j in S:
            for s in S:
                f = r.bone(f'foot{i}{j}{s}',b,(j*.054,s*.201,-.066))
                shoes.append((f,i,j,s))
                r.limb(f,O,(.031,s*.065,-.111),.036,.046,D)
    eyes(r,seats[0],.111,.118,.261,.064,Y)
    mouth(r,seats[0],(.129,0,.131),.079,.024)
    for s in S:
        r.limb(seats[0],(0,s*.152,.328),(.089,s*.224,.49),.021,.038,A)

    def pose(p, attack):
        k = swing(p) if attack else 0
        for i,b in enumerate(seats):
            q = p-.155*i
            lift = (1-i/4)**2*max(k,0)
            r.pose(b,(4*cos(q),7*sin(q)-54*lift,0),(-.122*lift,0,.033*cos(q)+.397*lift))
        for f,i,j,s in shoes:
            q = p-.155*i+.12*j
            r.pose(f,(0,s*36*sin(q),0),(0,0,.042*max(0,s*cos(q))))
    return r, r.animate(pose, 1.12, 8)


@enemy
def totem_trio():
    return tower(3)



@enemy
def yellow_door():
    r = model(.214,.245,.35)
    legs = []
    for s in S:
        for t in S:
            f = r.bone(f'leg{s}{t}',B,(.139*t,.26*s,0))
            legs.append((f,s*t))
            r.cone(f,O,(.056*t,.059*s,-.202),.054,.031,D)
            r.ball(f,(.049*t,.053*s,-.164),.045,T)
    r.bind(B,O,(.404,.765,.092),D)
    r.boards(B,(-.044,0,.457),(.066,.561,.837),'#fff584',glow=1.8)
    for s in S:
        r.box(B,(0,s*.313,.464),(.163,.088,.956),T)
        r.box(B,(-.031,s*.394,.455),(.046,.095,.858),'#dbbd85')
        for i in range(5):
            r.ball(B,(-.002,s*.394,.147+i*.153),(.015,.031,.053),'#a35749',outline=False)
        r.box(B,(.04,s*.413,.718),(.019,.132,.209),W,(s*24,-38,0))
    r.box(B,(0,0,.934),(.201,.798,.099),D)
    door = r.bone('hinge',B,(.056,.269,.048))
    r.bind(door,(0,-.268,.416),(.068,.538,.833),'#ffdf17')
    for z in (.211,.615):
        r.boards(door,(.038,-.271,z),(.028,.414,.324),'#b8810d')
        r.box(door,(.058,-.271,z),(.025,.355,.27),'#f3d529')
    r.ball(door,(.113,-.432,.421),.057,D)
    for i in range(4):
        z = .53+i*.069
        r.path(door,[(-.052,-.476,z),(.012,-.565,z),(.085,-.506,z),(.09,-.414+.047*sin(i/6),z-.029)],
               .032,.019,'#fff6dc')

    def pose(p, attack):
        k = swing(p) if attack else 0
        heavy(r,p,k,3)
        for f,s in legs:
            r.pose(f,(0,s*26*sin(p),0),(0,0,.051*max(0,s*cos(p))))
        r.pose(door,(0,0,24+11*sin(p)-54*min(0,k)-15*max(0,k)))
    return r, r.animate(pose, 1.27, -16)


@enemy
def stump_giant():
    r = model(.531,.403,.36)
    walk = steps(r,.187,D,.152)
    roots(r,['foot-1','foot1'])
    r.fluted(B,[(.336,-.308),(.258,-.157),(.327,.166),(.319,.358)],T,n=11)
    r.capped(B,(0,0,.355),(0,0,.372),.304,.302,A)
    rings(r,B,(0,0,.375),.332)
    for i in range(1,10):
        x,y = cos(i/10),sin(i/10)
        r.horn(B,(.365*x,.365*y,-.256),(.291*x,.291*y,.352),.081,.031,D if i%2 else T,seg=6)
    eyes(r,B,.281,.154,.118,.074,'#ffb927',INK,1.3)
    mouth(r,B,(.279,0,-.042),.17,.064)
    for i in range(-3,4):
        r.tendril(B,[(.257,.071*i,-.083),(.336,.063*i,-.163),(.292,.077*i,-.379+.056*abs(i))],
               .049,.008,A if i%2 else T)
    arms = pair(r,'club',0,.296,.127)
    for s,b in zip(S,arms):
        r.limb(B,(.328,s*.044,.159),(.211,s*.236,.246),.045,.067,D)
        r.limb(b,O,(.095,s*.155,-.145),.105,.081,T)
        r.cone(b,(.095,s*.155,-.145),(.249,s*.171,-.412),.079,.163,D,seg=8)
        r.ball(b,(.231,s*.161,-.321),(.156,.141,.129),G)
        r.cone(b,(.146,s*.154,-.231),(.312,s*.19,-.165),.063,.008,A)
    axe = r.bone('axe',B,(0,-.061,.362))
    r.box(axe,O,(.285,.091,.318),'#ce542a',(0,-21,0))
    r.box(axe,(.103,0,.065),(.051,.105,.286),'#c4c6b6',(0,-21,0))
    r.limb(axe,(-.066,0,.068),(-.406,0,.298),.043,.037,A)
    mushroom(r,B,.044,.208,.363,.088)

    def pose(p, attack):
        k = swing(p) if attack else 0
        walk(p,k)
        r.pose(axe,(0,14*sin(2*p-.13)+11*k,0))
        for s,b in zip(S,arms):
            r.pose(b,(s*9,-59+79*k if attack else s*25*sin(p),0))
    return r, r.animate(pose, 1.54, -5)


def steam(r,b,x,y,z):
    for i in range(3):
        r.ball(b,(x-.056*i,y,z+.08*i),.049+.018*i,W,alpha=.45-.085*i)


@enemy
def snail_cottage():
    r = model(.14,.531,.209)
    r.shell(B,(-.069,0,-.012),(.574,.236,.127),W)
    r.cone(B,(-.701,0,-.086),(-.296,0,0),.014,.129,A)
    head = r.bone('neck',B,(.304,0,.013))
    r.limb(head,O,(.176,0,.264),.117,.145,W)
    mouth(r,head,(.316,0,.242),.072,.026)
    stalks = pair(r,'feeler',.178,.061,.34,head)
    for s,b in zip(S,stalks):
        r.limb(b,O,(.044,s*.069,.198),.034,.061,A)
        r.ball(b,(.077,s*.084,.206),.035,INK)
    home = r.bone('house',B,(-.129,0,.087),(0,-7,0))
    r.fluted(home,[(.306,0),(.237,.215),(.26,.414)],'#e5b577')
    r.fluted(home,[(.414,.351),(.397,.441),(.261,.623),(.12,.708)],R)
    for i in range(13):
        x,y = cos(i/13),sin(i/13)
        r.ball(home,(.351*x,.351*y,.389),(.091,.071,.061),'#ce3921',(0,29,360*i/13))
        if i%2:
            r.ball(home,(.258*x,.258*y,.594),.059,W,outline=False)
    for s in S:
        r.ring(home,(0,s*.244,.211),.103,.026,D,SIDE)
        r.ball(home,(0,s*.25,.211),(.086,.024,.086),Y,glow=1.7)
        r.bind(home,(0,s*.276,.211),(.018,.014,.193),D)
    r.box(home,(.247,0,.126),(.074,.161,.254),D,bevel=.034)
    r.ball(home,(.292,-.039,.111),.023,Y)
    r.box(home,(-.216,0,.643),(.126,.144,.295),T)
    r.boards(home,(-.216,0,.779),(.162,.181,.069),D)
    smoke = r.bone('smoke',home,(-.216,0,.829))
    steam(r,smoke,0,0,0)
    r.limb(home,(-.197,-.164,.331),(-.526,-.164,.242),.013,.014,D)
    r.cone(home,(-.509,-.164,.046),(-.526,-.164,.289),.019,.016,D)
    for i,c in enumerate((W,'#4ba9ce')):
        r.box(home,(-.317-.122*i,-.164,.247-.035*i),(.084,.022,.124),c,(0,-13,0))

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B,scale=(1+.087*cos(p),1,1-.084*cos(p)))
        r.pose(home,(6*cos(p),5*sin(p-.13),0),(0,0,.02*sin(p)))
        r.pose(head,(0,31*k+7*sin(p),33*k))
        for s,b in zip(S,stalks):
            r.pose(b,(s*15*sin(p),21-16*cos(p)+14*k,0))
        r.pose(smoke,(0,13*sin(p),0),scale=.87+.24*cos(p))
    return r, r.animate(pose, 1.35, 11)


@enemy
def compost_elephant():
    r = model(.424,.439,.336)
    trot = quadruped(r,B,.252,.204,.424,.129,'#7a4630',A)
    r.shell(B,(-.077,0,.087),(.414,.337,.376),'#7a4630')
    for i in range(7):
        r.ball(B,(-.12+.36*cos(.3+i*.1),.3*sin(.3+i*.1),.0+.1*(i%3)),(.045,.05,.03),W,(20*i,30,0),outline=False)
    for i in range(3):
        for j in range(9):
            x,y = cos(j/9+.055*i),sin(j/9+.055*i)
            r.crag(B,(-.078+(.339-.036*i)*x,(.284-.034*i)*y,-.017+.143*i),
                   (.124,.159,.079),('#b8673a','#f08a34','#9cc845','#7a4630')[(i+j)%4],(0,-29,40*j+19*i))
    r.ball(B,(.262,0,.135),(.249,.266,.287),'#96593a')
    ears = pair(r,'rhubarb',.201,.169,.221)
    for s,b in zip(S,ears):
        for i in range(3):
            r.plume(b,(0,s*(.184+.042*sin(i/4)),.112-.131*i),(.064,.201,.133),G,(-s*19*i,0,0))
            r.cone(b,(.057,0,0),(.058,s*.342,.184-.157*i),.023,.008,L,outline=False)
        r.tendril(B,[(.379,s*.127,.061),(.511,s*.188,-.037),(.634,s*.203,.068)],.061,.009,W)
        r.path(B,[(.399,s*.189,.228),(.456,s*.143,.291),(.481,s*.093,.248)],.023,.018,'#ff8b89')
    eyes(r,B,.441,.125,.186,.067)
    trunk = r.bone('trunk',B,(.441,0,.136))
    tip = r.bone('tip',trunk,(.117,0,-.229))
    r.limb(trunk,O,(.117,0,-.229),.11,.086,'#b8673a')
    r.path(tip,[O,(.044,0,-.167),(.174,0,-.138)],.09,.06,'#b8673a')
    r.ring(tip,(.174,0,-.138),.052,.017,A,F)
    r.ring(trunk,(.073,0,-.146),.085,.017,D,(0,-26,0))
    pile = r.bone('heap',B,(-.091,0,.368))
    mushroom(r,pile,-.119,.066,.011,.115)
    mushroom(r,pile,-.207,-.064,-.037,.081)
    for s in S:
        r.lathe(pile,[(.037,0),(.073,.033),(.089,.108)],W,(.023,s*.184,-.034),n=7)
    r.lathe(pile,[(.075,0),(.036,.073),(.076,.146)],W,(.068,0,.036))
    for z in (.049,.188):
        r.crag(pile,(.068,0,z),(.092,.091,.037),R)
    r.cone(pile,(.068,0,.188),(.112,0,.278),.017,.01,D)
    smoke = r.bone('steam',pile,(-.047,0,.199))
    steam(r,smoke,0,0,0)

    def pose(p, attack):
        k = swing(p) if attack else 0
        trot(p,17)
        hit,back,still = max(0,k),max(0,-k),1-abs(k)
        heavy(r,p,0)
        if attack:
            r.pose(B,(5*cos(p)*still,12*hit-9*back,4*sin(p)*still),(.07*hit-.05*back,0,.032*cos(2*p)*still))
        r.pose(pile,(7*sin(p-.135),8*cos(p),0),(0,0,.037*sin(2*p-.146)))
        r.pose(smoke,scale=.82+.29*sin(p))
        r.pose(trunk,(0,17*sin(p)*still-125*back-42*hit,12*cos(p)*still),scale=1+.1*hit)
        r.pose(tip,(0,-17*cos(p-.132)*still-45*back+16*hit,0))
        for s,b in zip(S,ears):
            r.pose(b,(s*9*cos(p),0,s*(24*sin(p-.124)+22*k)))
    return r, r.animate(pose, 1.55, 9)


def wheelbarrow_mole():
    r = model(.13, .5, .28)
    r.fur(B, (-.27, 0, .22), (.24, .25, .3), '#4b3a5c')
    r.ball(B, (-.17, 0, .17), (.17, .2, .22), '#7d6590')
    head = r.bone('head', B, (-.18, 0, .47))
    r.mane(head, O, (.18, .17, .15), '#4b3a5c')
    r.cone(head, (.1, 0, 0), (.27, 0, -.02), .1, .05, '#7d6590')
    r.ball(head, (.28, 0, -.01), .065, '#ff8fa0')
    eyes(r, head, .12, .09, .07, .045, W)
    r.fluted(head, [(.3, 0), (.29, .025), (.16, .04), (.14, .15), (.02, .17)], Y, (-.02, 0, .09))
    r.ring(head, (-.02, 0, .145), .15, .022, R)
    feet = pair(r, 'foot', -.27, .13, .05, 'root')
    for f in feet:
        r.paw(f, (.04, 0, 0), (.14, .09, .06), '#ff8fa0')
    cart = r.bone('cart', B, (.36, 0, .02))
    r.shroud(cart, [(-.27, .12), (.24, .12), (.34, .36), (-.34, .36)], .42, G, rot=SIDE)
    r.boards(cart, (0, 0, .345), (.6, .36, .05), D, outline=False)
    for s in S:
        r.cone(cart, (-.2, s*.21, .2), (-.5, s*.21, .28), .03, .03, T)
        r.ball(cart, (-.5, s*.21, .28), (.07, .06, .055), '#ff8fa0')
        r.limb(cart, (-.5, s*.21, .28), (-.6, s*.22, .3), .055, .07, '#4b3a5c')
        r.cone(cart, (-.18, s*.13, .13), (-.2, s*.13, -.08), .026, .026, T)
    tyre = r.bone('tyre', cart, (.22, 0, .01))
    r.ring(tyre, O, .105, .04, INK, SIDE)
    for a in (0, 90):
        r.box(tyre, O, (.18, .04, .035), Y, (0, a, 0))
    load = [r.bone(f'load{i}', cart, (x, y, .38)) for i, (x, y) in enumerate(((.17, .08), (-.06, -.09), (-.17, .1), (.12, -.12)))]
    for i, b in enumerate(load):
        if i == 1:
            r.cone(b, O, (0, 0, .15), .055, .05, W)
            r.fluted(b, [(.16, 0), (.15, .05), (.09, .12), (.02, .14)], R, (0, 0, .12))
            for x, y in ((.09, -.06), (.1, .06), (0, -.11)):
                r.ball(b, (x, y, .185), .026, W, outline=False)
        else:
            r.ball(b, (0, 0, .04), (.13, .12, .12), L)
            eyes(r, b, .1, .055, .07, .04, INK, None)
            r.ball(b, (0, 0, .16), (.045, .045, .04), R)

    def pose(p, attack):
        k = swing(p) if attack else 0
        r.pose(B, (3*sin(p), 0, 0), (.09*k, 0, .015*abs(sin(p))))
        r.pose(head, (0, 6*sin(2*p)+7*k, 5*sin(p)))
        for s, f in zip(S, feet):
            r.pose(f, (0, 0, 0), (s*.09*sin(p), 0, .06*max(0, s*cos(p))))
        r.pose(cart, (0, 3*sin(2*p)-9*max(0, -k)+4*max(0, k), 0))
        r.pose(tyre, (0, 180*p, 0))
        for i, b in enumerate(load):
            r.pose(b, (7*sin(p, i/4), 6*cos(p, i/4), 0), (0, 0, .025*abs(sin(p, i/4))+.05*max(0, k)))
    return r, r.animate(pose, 1.21, 12)


ENEMIES['wheelbarrow_mole'] = (wheelbarrow_mole, 128, 1.6, True)
