"""bogie_wap7: fabricated Co-Co motor bogie. Wheel 1.092 m, axles at specs.WAP7['axle_offsets'], wing axle boxes on coil pairs, secondary coil pairs, 3 axle-hung motors, tread brakes, sandboxes.
Run: tools/slot.sh python3 blender/assets/bogie_wap7.py [draft]   Origin: pivot centre at rail top, +X front."""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from bogie_common import *; from specs import WAP7
S = begin(11); R = WAP7['wheel_d'] / 2; XS = WAP7['axle_offsets']; Y = 1.12; YS = [I, MY]
f, cast = S['frame'], S['cast']
AXL = [k @ T(x) for x in XS for k in YS]                       # every axle box, both sides
OUTW = [k @ T(x) @ m for x, m in zip(XS, (I, I, MX)) for k in YS]  # local +X looks at the frame leg next to the box

# ===== wheelset =====
def wheel():
    back = [(.112, .765, 0), (.158, .765, 0), (.168, .772, 0), (.180, .800, 0), (.220, .826, 0), (.290, .832, 0), (.370, .838, 0), (R - .080, .858, 0), (R - .069, .806, 0), (R - .064, .800, 0)]
    rim = [(R - .004, .800, 0), (R + .010, .8015, 1), (R + .0245, .806, 1), (R + .0285, .813, 1), (R + .015, .828, 1), (R + .004, .8345, 1), (R, .855, 1), (R - .005, .925, 1), (R - .011, .932, 0), (R - .064, .933, 0), (R - .070, .927, 0)]
    web = [(R - .080, .908, 0), (.370, .872, 0), (.290, .864, 0), (.220, .872, 0), (.186, .900, 0), (.174, .945, 0), (.160, .972, 0), (.112, .972, 0)]
    return lathe(back + rim + web, 54, [S['wheel'], S['tread']])
part(wheel(), [I, C2], node='wheelset')
hf = [(.098, 0), (.098, .24), (.104, .27), (.104, .56), (.112, .59), (.112, .98), (.094, .99), (.094, 1.03), (.078, 1.04), (.078, 1.18)]
part(lathe([(0, -1.18, 0)] + [(r, -y, 0) for r, y in hf[::-1]] + [(r, y, 0) for r, y in hf[1:]] + [(0, 1.18, 0)], 28, [S['axle']]), node='wheelset')

# ===== side frame: arches over the boxes, wells for the secondary springs =====
a, b, c = XS
bot = fil([(-2.96, .845), (a + .42, .845, .05), (a + .485, .50, .07), (b - .485, .50, .07), (b - .42, .845, .05), (b + .42, .845, .05), (b + .485, .50, .07), (c - .485, .50, .07), (c - .42, .845, .05), (2.96, .845)], .05, 5, False)
top = fil([(-2.96, .985), (a + .40, .985, .09), (a + .64, .745, .06), (b - .64, .745, .06), (b - .40, .985, .09), (b + .40, .985, .09), (b + .64, .745, .06), (c - .64, .745, .06), (c - .40, .985, .09), (2.96, .985)], .05, 5, False)
w1, w2 = (a + b) / 2, (b + c) / 2; prof = bot + top[::-1]; hol = [oval(w1, .620, .30, .10), oval(w2, .620, .34, .10)]
part([prism(prof, Y + .078, Y + .094, f, bev=0, holes=hol)], YS); part([prism(prof, Y - .094, Y - .078, f, bev=0)], YS, dens=.5)
part([ribbon(bot[::-1], .018, Y - .118, Y + .118, f), ribbon(top, .018, Y - .118, Y + .118, f)], YS, dens=.9)
part([weld([(x, Y + .098, z + .004) for x, z in bot], .005), weld([(x, Y + .098, z - .004) for x, z in top], .005)], YS, dens=.6)
rb = []
for x in (a - .19, a + .19, b - .19, b + .19, c - .19, c + .19): rb.append(bx((.014, .026, .136), (x, Y + .104, .915), f, .003, 1))
for x in (w1 - .26, w1 + .26, w2 - .28, w2 + .28): rb.append(bx((.014, .026, .235), (x, Y + .104, .622), f, .003, 1))
for w, L_ in ((w1, .30), (w2, .34)): o = prism(oval(w, .620, L_ + .036, .136, 8), Y + .086, Y + .106, f, bev=.003, holes=[oval(w, .620, L_, .10, 8)]); rb.append(o)
part(rb, YS, dens=.9)

# ===== axle boxes (local x = 0 at the axle) =====
o = [prism(hull((0, R, .168), (0, R + .06, .150), n=40), Y - .085, Y + .085, cast, bev=.014, seg=3), prism(fil([(-.40, .385), (-.40, .425), (-.17, .47), (-.10, .62), (.10, .62), (.17, .47), (.40, .425), (.40, .385), (.20, .350), (-.20, .350)], .035), Y - .070, Y + .070, cast, bev=.010), prism(fil([(-.11, .66), (.11, .66), (.085, .745), (-.085, .745)], .02), Y - .06, Y + .06, cast, bev=.008)]
o += [lathe([(0, .418, 0), (.116, .418, 0), (.128, .424, 0), (.128, .440, 0), (.120, .444, 0), (.050, .446, 0), (.045, .470, 0), (0, .472, 0)], 28, [cast], (sx * .295, Y, 0), 'Z') for sx in (-1, 1)]
o += [prism(hull((sx * .295, .40, .022), (sx * .17, .47, .02), (sx * .17, .37, .015), n=12), Y + .066, Y + .082, cast, bev=.004) for sx in (-1, 1)]
part(o, AXL)
part([lathe([(.150, Y + .080, 0), (.156, Y + .088, 0), (.156, Y + .104, 0), (.146, Y + .113, 0), (.092, Y + .117, 0), (.088, Y + .134, 1), (.078, Y + .142, 1), (.030, Y + .145, 1), (0, Y + .146, 1)], 44, [cast, S['yellow']], (0, 0, R))], AXL, dens=1.3)
bolts(ring_bolts((0, Y + .110, R), '+Y', .124, 8, .026, .39) + ring_bolts((0, Y + .142, R), '+Y', .055, 4, .016, .6), 'galv', True, AXL)
SP = [k @ T(sx * .295) for k in AXL for sx in (-1, 1)]
part([coil(.0875, .0165, 4.6, .444, .838, S['spring'], (0, Y), 6, 17)], SP, dens=1.1); part([coil(.052, .010, 7, .446, .836, S['spring'], (0, Y), 4, 10, -1)], SP, dens=.5)
part([lathe([(.05, .795, 0), (.114, .800, 0), (.120, .806, 0), (.120, .846, 0)], 28, [cast], (0, Y, 0), 'Z')], SP, dens=.7)
# guide link from the box ear to the frame leg
GY = Y + .165; gz = .635
part([prism(hull((.02, gz, .046), (.54, gz, .046), n=20), GY - .016, GY + .016, cast, bev=.008)] + [lathe([(0, GY - .045, 0), (.028, GY - .045, 0), (.030, GY - .034, 1), (.050, GY - .032, 0), (.058, GY - .028, 0), (.058, GY + .028, 0), (.050, GY + .032, 1), (.034, GY + .034, 2), (.030, GY + .044, 2), (0, GY + .045, 2)], 24, [cast, S['rubber'], S['steel']], (x, 0, gz)) for x in (.02, .54)]
     + [prism(fil([(-.05, gz - .06), (.09, gz - .06), (.09, gz + .06), (-.05, gz + .06)], .02), Y + .07, GY - .040, cast, bev=.006), prism(fil([(.46, gz - .085), (.62, gz - .085), (.62, gz + .085), (.46, gz + .085)], .02), Y + .09, GY - .040, f, bev=.006)], OUTW)
# primary dampers on the outer axles
DP = [k @ T(x) @ m for x, m in ((a, MX), (c, I)) for k in YS]; DYY = Y + .165
part(damper((.375, DYY, .455), (.405, DYY, .905), .040, w=.062), DP, dens=1.3)
part([prism(hull((.375, .455, .046), (.36, .40, .03), (.30, .41, .02), n=12), DYY + s_ * .046 - .007, DYY + s_ * .046 + .007, cast, bev=.003) for s_ in (-1, 1)] + [bx((.11, .10, .05), (.345, Y + .10, .402), cast, .008), bx((.13, .10, .10), (.405, DYY - .025, .952), f, .006)], DP)

# ===== secondary suspension: coil pairs in the wells =====
SS = [k @ T(w + sx * .145) for w in (w1, w2) for sx in (-1, 1) for k in YS]
part([coil(.1055, .0185, 4.6, .782, 1.165, S['spring'], (0, Y), 7, 20)], SS, dens=1.1); part([coil(.064, .0125, 6.2, .784, 1.162, S['spring'], (0, Y), 4, 12, -1)], SS, dens=.5)
part([lathe([(0, .763, 0), (.136, .763, 0), (.138, .770, 0), (.138, .778, 0), (.132, .784, 0), (.05, .786, 0), (.045, .815, 0), (0, .817, 0)], 32, [cast], (0, Y, 0), 'Z'), lathe([(0, 1.13, 0), (.045, 1.132, 0), (.052, 1.162, 0), (.130, 1.164, 0), (.136, 1.168, 0), (.136, 1.186, 1), (.128, 1.196, 1), (0, 1.198, 1)], 32, [cast, S['rubber']], (0, Y, 0), 'Z')], SS, dens=.8)
# secondary vertical dampers + yaw damper
VD = [k @ T(w) for w in (w1, w2) for k in YS]; VY = Y + .20
part(damper((0, VY, .60), (.0, VY, 1.130), .042, w=.066), VD, dens=1.3)
part([prism(hull((0, .60, .048), (0, .53, .04), n=14), VY + s_ * .050 - .007, VY + s_ * .050 + .007, f, bev=.003) for s_ in (-1, 1)] + [bx((.12, .16, .05), (0, Y + .175, .525), f, .006), bx((.13, .13, .03), (0, VY, 1.185), f, .005)], VD)
YY = Y + .27; part(damper((b - .46, YY, .905), (b + .36, YY, .925), .048, 'yellow', 'Z', .5, .072), YS, dens=1.3)
part([bx((.12, .24, .016), (b - .46, Y + .215, .905 + s_ * .054), f, .004) for s_ in (-1, 1)] + [bx((.15, .018, .16), (b - .46, Y + .104, .905), f, .004)] + [bx((.12, .13, .016), (b + .36, YY, .925 + s_ * .054), f, .004) for s_ in (-1, 1)] + [bx((.12, .016, .33), (b + .36, YY - .062, 1.03), f, .004), bx((.20, .15, .016), (b + .36, YY - .04, 1.19), f, .004)], YS)
bolts([((b + .36 + sx * .042, YY - .054, z), (0, 1, 0), .022) for sx in (-1, 1) for z in (1.06, 1.14)], 'galv', inst=YS)

# ===== transoms, head beams, rail guards, sandboxes =====
part([bx((.17, 2.05, .235), (x, 0, .622), f, .012) for x in (a + 1.02, 1.0)] + [bx((.62, .60, .20), (.40 - .40 - .30 + .0, 0, .90), f, .02)], dens=.35)
part([bx((.12, 2.36, .14), (sx * 2.90, 0, .915), f, .012, 3) for sx in (-1, 1)] + [bx((.05, .30, .22), (sx * 2.90, 0, .80), f, .01) for sx in (-1, 1)], dens=.6)
END = [k @ m for m in (I, MX) for k in YS]; EX = 2.72
def tank():
    P_ = fil([(EX - .175, .83), (EX - .175, .55), (EX - .06, .40), (EX + .10, .40), (EX + .175, .52), (EX + .175, .83)], .03)
    o = [prism(P_, Y - .16, Y + .17, f, bev=.012, seg=3)]
    o += [bx((.014, .345, .30), (EX + dx, Y + .005, .68), f, .003, 1) for dx in (-.183, .183)] + [bx((.33, .016, .025), (EX, Y + .175, .56), f, .004), bx((.33, .016, .025), (EX, Y + .175, .79), f, .004)]
    o += [lathe([(.075, .0, 0), (.075, .05, 0), (.088, .052, 0), (.092, .058, 0), (.092, .074, 0), (.086, .080, 0), (.02, .084, 0), (0, .084, 0)], 28, [S['cast']], (0, 0, 0))]; o[-1].matrix_world = T(EX, Y + .13, .69) @ Matrix.Rotation(.55, 4, 'X'); o.append(bx((.20, .022, .03), (0, 0, 0), S['red'], .006)); o[-1].matrix_world = T(EX, Y + .205, .736) @ Matrix.Rotation(.55, 4, 'X')
    return o
part(tank(), END, dens=.9)
part([sweep(curve([(EX - .05, Y - .06, .42), (EX - .07, Y - .10, .33), (EX - .12, .92, .22), (EX - .20, .875, .12), (EX - .255, .865, .065)], 20), .020, S['rubber'], 10), sweep([(EX - .245, .866, .075), (EX - .285, .862, .035)], .023, S['galv'], 10), bx((.09, .08, .09), (EX - .05, Y - .05, .44), S['motor'], .01), bx((.03, .05, .34), (EX - .16, .955, .40), f, .004), bx((.05, .10, .03), (EX - .16, .91, .22), f, .004)], END)
part([prism(fil([(.76, .86), (.94, .86), (.93, .30), (.90, .115), (.80, .115), (.78, .30)], .02), 2.925, 2.945, f, 'X', bev=.004), prism([(2.80, .84), (2.925, .84), (2.925, .30)], .845, .859, f, bev=.003), bx((.03, .13, .09), (2.957, .85, .165), S['yellow'], .004)], END, dens=.9)
bolts([((2.945, y, z), (1, 0, 0), .028) for y in (.80, .90) for z in (.80, .73)] + [((2.972, y, .165), (1, 0, 0), .02) for y in (.81, .89)], 'galv', inst=END)

# ===== traction motors, gear cases (local to each axle, motor towards +X for the first two, -X for the last) =====
MOT = [T(x) @ m for x, m in zip(XS, (I, I, C2))]; mx, mz = .565, .610
mp = [(0, -.66, 0), (.10, -.66, 0), (.11, -.64, 0), (.25, -.63, 0), (.275, -.60, 0), (.285, -.52, 0), (.33, -.50, 0), (.335, -.47, 0), (.335, .36, 0), (.33, .39, 0), (.285, .41, 0), (.275, .52, 0), (.24, .55, 0), (.10, .555, 0), (.10, .60, 0)]
mo = [lathe(mp, 40, [S['motor']], (mx, 0, mz))] + [lathe([(.330, y - .012, 0), (.350, y - .010, 0), (.350, y + .010, 0), (.330, y + .012, 0)], 40, [S['motor']], (mx, 0, mz)) for y in (-.36, -.22, -.06, .10, .25)]
mo += [prism(hull((0, R, .155), (mx - .20, mz, .20), n=24), y0, y0 + .22, S['motor'], bev=.012) for y0 in (-.56, .22)] + [sweep([(0, y, R) for y in (-.72, -.5, 0, .5, .58)], .128, S['motor'], 24)]
mo += [bx((.30, .34, .10), (mx + .02, -.30, mz + .36), S['motor'], .012), bx((.24, .28, .05), (mx + .02, -.30, mz + .43), S['rubber'], .012), bx((.24, .30, .05), (mx + .02, -.30, mz + .475), S['rubber'], .012), bx((.16, .20, .12), (mx + .24, .18, mz + .25), S['motor'], .012), bx((.12, .30, .10), (mx + .36, 0, mz - .02), S['motor'], .012)]
part(mo, MOT, dens=.6)
part([prism(hull((0, R, .430), (mx, mz, .185), n=44), .595, .745, S['motor'], bev=.022, seg=3), prism(hull((0, R, .452), (mx, mz, .207), n=44), .663, .677, S['motor'], bev=.003, seg=1), lathe([(.14, .745, 0), (.175, .748, 0), (.175, .760, 0), (.14, .764, 0)], 32, [S['cast']], (0, 0, R))], MOT, dens=.7)
part([sweep(curve([(mx + .24, .10 + k * .07, mz + .30), (mx + .22, .14 + k * .07, mz + .42), (mx + .02, .30 + k * .07, 1.02), (mx - .10, .40 + k * .07, 1.20)], 14), .021, S['cable'], 8) for k in range(3)], MOT, dens=.7)

# ===== tread brakes: shoe, holder, hanger, actuator, pull rod =====
def shoe():
    A_ = np.linspace(-.40, .32, 7); arc = lambda r: [(r * math.cos(t), R + r * math.sin(t)) for t in A_]
    o = [prism(arc(R + .003) + arc(R + .052)[::-1], .826, .926, S['pad'], bev=.004, seg=1), prism(arc(R + .054) + arc(R + .074)[::-1], .840, .912, cast, bev=.004, seg=1)]
    o += [prism(hull((R + .085, R - .10, .030), (R + .085, R + .10, .030), (R + .125, R, .034), n=12), .846, .906, cast, bev=.006), sweep([(R + .115, .80, R), (R + .115, .97, R)], .017, S['steel'], 12)]
    o += [prism(hull((R + .115, R, .034), (R + .10, .90, .028), n=14), y - .010, y + .010, cast, bev=.004) for y in (.822, .950)]; o.append(sweep([(R + .10, .80, .90), (R + .10, .99, .90)], .016, S['steel'], 10)); return o
SH = [k @ T(x) @ m for x in XS for m in (I, MX) for k in YS]; part(shoe(), SH, dens=.8)
ACT = [k @ T(x) @ m for x, m in zip(XS, (MX, MX, I)) for k in YS]
part([lathe([(.0, 0, 0), (.03, 0, 1), (.032, .05, 0), (.080, .055, 0), (.105, .070, 0), (.105, .115, 0), (.112, .118, 0), (.112, .134, 0), (.105, .138, 0), (.100, .185, 0), (.080, .20, 0), (.03, .205, 0), (0, .206, 0)], 28, [S['motor'], S['steel']], (R + .118, .72, R + .165)), prism(hull((R + .115, R + .02, .030), (R + .12, R + .165, .034), n=12), .700, .722, cast, bev=.005), sweep(curve([(R + .12, .84, R + .27), (R + .13, .85, .87), (R + .16, .96, .93)], 12), .011, S['rubber'], 8)], ACT, dens=.8)
part([sweep([(-R - .13, .985, .315), (-R + .10, .985, .245), (R - .10, .985, .245), (R + .13, .985, .315)], .015, S['cast'], 10), sweep([(.06, .985, .245), (.24, .985, .245)], .024, S['galv'], 6)] + [prism(hull((sx * (R + .115), R, .030), (sx * (R + .13), .315, .026), n=12), .976, .994, cast, bev=.004) for sx in (-1, 1)] + [bx((.02, .10, .10), (sx * (R + .10), .985, .90), f, .004) for sx in (-1, 1)], AXL, dens=.8)

# ===== pipes, cables, sensors, earthing =====
yo = Y + .106
part([pipe([(-2.55, yo, .955), (a + .42, yo, .955), (a + .62, yo, .725), (b - .62, yo, .725), (b - .42, yo, .955), (b + .42, yo, .955), (b + .62, yo, .725), (c - .62, yo, .725), (c - .42, yo, .955), (2.55, yo, .955)], .011, S['galv'], .06), pipe([(-2.50, yo, .925), (a + .36, yo, .925), (a + .57, yo, .690)], .0085, S['cable'], .06), pipe([(c - .57, yo, .690), (c - .36, yo, .925), (2.50, yo, .925)], .0085, S['cable'], .06)]
     + [bx((.026, .022, .05), (x, yo + .002, .94), S['galv'], .003, 1) for x in (-2.35, -2.05, -1.68, -.25, .02, .27, 1.82, 2.12, 2.38)], YS, dens=.8)
part([sweep(curve([(.06, Y + .135, R + .11), (.10, Y + .19, R + .20), (.09, Y + .185, .84), (.07, Y + .115, .93)], 18), .0105, S['cable'], 8), bx((.055, .035, .06), (.06, Y + .125, R + .098), S['galv'], .006)], AXL)
part([lathe([(.082, Y + .138, 0), (.084, Y + .168, 0), (.076, Y + .186, 0), (.050, Y + .190, 0), (.046, Y + .202, 0), (0, Y + .204, 0)], 28, [S['motor']], (0, 0, R))], [k @ T(x) for x, k in ((a, I), (b, MY), (c, I))], dens=1.2)
part([bx((.22, .085, .16), (w2 - .02, Y + .145, .60), S['motor'], .010), bx((.23, .012, .17), (w2 - .02, Y + .19, .60), S['motor'], .004)], [], dens=1)
if not PARTS[-1]['inst']: bpy.data.objects.remove(PARTS.pop()['o'])
def tx(s, h, x, z, m='white'): part([text(s, h, T(0, Y + .0955, z) @ FACE_Y, m)], [T(x), T(x) @ C2], dens=2)
tx('SAND', .05, 2.45 - .0, .885); tx('1092', .045, -2.36, .885)
part([text('SAND', .055, T(EX, Y + .1715, .625) @ FACE_Y)], [I, C2, T(-2 * EX), C2 @ T(-2 * EX)], dens=2)
PARTS_ = PARTS
part([bx((.014, .003, .085), (.085, Y + .1165, R + .085), S['white'], 0, rot=(0, .78, 0))], AXL, dens=2)

if __name__ == '__main__':
    finish('bogie_wap7', {'frame': [(0, 0, 0)], 'wheelset': [(x, 0, R) for x in XS]}, draft='draft' in sys.argv,
        shots=[((3.9, 4.3, 1.35), (.25, .5, .55), 35), ((0, 7.2, .8), (0, 1, .6), 45), ((3.5, 2.5, .9), (2.0, 1.0, .6), 40), ((3.4, -1.8, 3.0), (0, 0, .5), 35)])
