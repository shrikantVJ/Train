"""icf_bogie: all-coil ICF trailing bogie (also under the EMU cars). Wheelbase 2.896 m, wheel 0.915 m. Axle boxes with wing arms on guide springs, bolster on two nests of
secondary coils above a swinging lower beam, clasp brakes on the treads. General arrangement follows the usual ICF drawing; sections and fittings are approximate.
Run: tools/slot.sh python3 blender/assets/icf_bogie.py [draft]"""
import sys; sys.path.insert(0, '/home/user/work/khidki/blender/assets'); from bogie_common import *
S = begin(); R = .4575; A = 1.448; Y = 1.08; f, cast = S['frame'], S['cast']
def wheel():
    rim = [(R - .004, .800, 0), (R + .010, .8015, 1), (R + .0245, .806, 1), (R + .0285, .813, 1), (R + .015, .828, 1), (R + .005, .8335, 1), (R + .0012, .842, 1), (R, .862, 1), (R - .004, .920, 1), (R - .010, .9265, 0), (R - .060, .9275, 0), (R - .066, .922, 0)]
    web = [(R - .074, .905, 0), (.350, .886, 0), (.300, .876, 0), (.190, .884, 0), (.150, .905, 0), (.140, .940, 0), (.132, .960, 0), (.096, .960, 0)]; back = [(.096, .775, 0), (.138, .775, 0), (.146, .781, 0), (.156, .815, 0), (.190, .838, 0), (.300, .842, 0), (.350, .854, 0), (R - .074, .860, 0), (R - .064, .806, 0)]
    return lathe(back + rim + web, 52, [S['wheel'], S['tread']])
part(wheel(), [I, C2], node='wheelset')
half = [(.080, 0), (.080, .66), (.0965, .74), (.0965, .965), (.080, .975), (.064, 1.0), (.064, 1.15)]
part(lathe([(0, -1.15, 0)] + [(r, -y, 0) for r, y in half[::-1]] + [(r, y, 0) for r, y in half[1:]] + [(0, 1.15, 0)], 30, [S['axle']]), node='wheelset')
part([lathe([(.0965, .02, 0), (.24, .02, 0), (.245, .026, 0), (.245, .05, 0), (.215, .075, 0), (.245, .10, 0), (.245, .124, 0), (.24, .13, 0), (.0965, .13, 0)], 30, [cast])], node='wheelset') # alternator pulley
# ===== side frame: straight box with a dropped centre
bot = fil([(-1.99, .795), (-.98, .795, .10), (-.72, .655, .10), (.72, .655, .10), (.98, .795, .10), (1.99, .795)], .08, 6, closed=False); top = [(-1.99, .985), (1.99, .985)]
prof = bot + [(1.99, .985), (-1.99, .985)]
part([prism(prof, Y + .058, Y + .070, f, bev=0)], [I, C2]); part([prism(prof, Y - .070, Y - .058, f, bev=0)], [I, C2], dens=.6)
part([ribbon(bot[::-1], .014, Y - .088, Y + .088, f), bx((3.98, .176, .014), (0, Y, .985), f, .003), bx((.014, .160, .19), (1.985, Y, .89), f, .003), bx((.014, .160, .19), (-1.985, Y, .89), f, .003)], [I, C2])
part([weld([(x, Y + .073, z + .003) for x, z in bot]), weld([(-1.97, Y + .073, .976), (1.97, Y + .073, .976)])], [I, C2], dens=.8)
part([bx((.012, .020, .165), (x, Y + .079, .89), f, .003) for x in (-1.93, -1.02, 1.02, 1.93)] + [bx((.012, .020, .30), (x, Y + .079, .82), f, .003) for x in (-.62, -.36, .36, .62)], [I, C2])
# headstocks and transoms
part([bx((.16, 2.0, .14), (1.90, 0, .90), f, .010), bx((.012, 2.02, .20), (1.985, 0, .90), f, .003)], [I, C2]); part([bx((.18, 2.05, .20), (.47, 0, .86), f, .010), bx((.24, 2.05, .014), (.47, 0, .965), f, .003), bx((.24, 2.05, .014), (.47, 0, .755), f, .003)], [I, C2], dens=.8)
# ===== axle box with wings, two guide spring sets on each box
def abox():
    o = [lathe([(.165, Y - .10, 0), (.175, Y - .095, 0), (.175, Y + .085, 0), (.165, Y + .092, 0), (.10, Y + .094, 0)], 40, [cast], (A, 0, R)), prism(fil([(A - .40, .365), (A - .37, .345), (A - .19, .345), (A - .12, .305), (A + .12, .305), (A + .19, .345), (A + .37, .345), (A + .40, .365), (A + .40, .395), (A + .19, .42), (A + .15, .53), (A - .15, .53), (A - .19, .42), (A - .40, .395)], .02), Y - .075, Y + .075, cast, bev=.010, seg=2)]
    o += [lathe([(.150, Y + .090, 0), (.152, Y + .112, 0), (.146, Y + .118, 0), (.085, Y + .120, 0), (.078, Y + .140, 0), (.070, Y + .146, 0), (0, Y + .147, 0)], 36, [cast], (A, 0, R))]; o += [bx((.05, .10, .05), (A, Y, .56), cast, .010), bx((.20, .13, .014), (A, Y, .595), S['rubber'], .003)] # crown stop
    for sx in (-1, 1): x = A + sx * .285; o += [lathe([(0, .335, 0), (.048, .335, 0), (.054, .342, 0), (.054, .372, 0), (.128, .392, 0), (.132, .400, 0), (.132, .412, 0), (.100, .418, 0)], 26, [cast], (x, Y, 0), 'Z')]
    return o
part(abox(), Q4)
part([coil(.093, .0165, 6.0, .412, .775, S['spring'], (A + sx * .285, Y), 8, 22, sx) for sx in (-1, 1)], Q4)
part([lathe([(0, .30, 0), (.030, .30, 1), (.032, .31, 1), (.032, .60, 0), (.052, .604, 0), (.056, .612, 0), (.056, .76, 0), (.070, .764, 0), (.070, .795, 0)], 20, [S['damper'], S['steel']], (A + sx * .285, Y, 0), 'Z') for sx in (-1, 1)] + [lathe([(.06, .752, 0), (.128, .756, 0), (.134, .764, 0), (.134, .782, 0), (.128, .795, 0), (.05, .796, 0)], 26, [f], (A + sx * .285, Y, 0), 'Z') for sx in (-1, 1)], Q4) # dash pot guides and spring seats
bolts([p for p in ring_bolts((A, Y + .118, R), '+Y', .122, 6, .017)], 'steel', inst=Q4)
# safety strap round each wing
part([sweep([(A + sx * .40, Y + .05, .79), (A + sx * .43, Y + .05, .62), (A + sx * .43, Y + .05, .40), (A + sx * .41, Y + .05, .315), (A + sx * .30, Y + .05, .295)], .010, S['galv'], 6) for sx in (-1, 1)], Q4, dens=.8)
# ===== bolster and secondary suspension, outside the frame dip
part([prism(fil([(-1.30, .80), (-1.05, .80), (-.72, .90), (.72, .90), (1.05, .80), (1.30, .80), (1.30, 1.00), (.60, 1.055), (-.60, 1.055), (-1.30, 1.00)], .03), -.16, .16, f, 'X', bev=.008), bx((.42, .52, .035), (0, 1.13, 1.045), f, .006), bx((.42, .52, .035), (0, -1.13, 1.045), f, .006)])
part([lathe([(0, 1.05, 0), (.20, 1.05, 0), (.21, 1.058, 0), (.21, 1.10, 0), (.12, 1.105, 0), (.10, 1.14, 0), (0, 1.142, 0)], 32, [cast], (0, 0, 0), 'Z')])
YS = Y + .02
part([coil(.120, .0205, 5.2, .315, .795, S['spring'], (sx * .185, YS), 8, 24, sx) for sx in (-1, 1)] + [coil(.070, .0125, 7.5, .325, .790, S['spring'], (sx * .185, YS), 6, 18, -sx) for sx in (-1, 1)], [I, C2])
part([lathe([(0, .79, 0), (.150, .79, 0), (.156, .797, 0), (.156, .820, 0), (.10, .828, 0), (.10, .90, 0)], 26, [cast], (sx * .185, YS, 0), 'Z') for sx in (-1, 1)] + [lathe([(.04, .30, 0), (.150, .30, 0), (.156, .307, 0), (.156, .324, 0), (.150, .330, 0), (.05, .332, 0)], 26, [cast], (sx * .185, YS, 0), 'Z') for sx in (-1, 1)], [I, C2])
# lower spring beam: a trough across the bogie hung from the frame by inclined links
part([prism(fil([(-.37, .250), (.37, .250), (.37, .300), (-.37, .300)], .012), Y - .16, Y + .16, f, bev=.004), bx((.10, 1.9, .10), (-.20, 0, .275), f, .008), bx((.10, 1.9, .10), (.20, 0, .275), f, .008), bx((.70, .012, .11), (0, Y + .165, .285), f, .003)], [I, C2])
part([prism(hull((sx * .40, .285, .034), (sx * .475, .70, .034), n=16), Y + sy * .105 - .012, Y + sy * .105 + .012, S['galv'], bev=.003) for sx in (-1, 1) for sy in (-1, 1)] + [cy(.022, .30, (sx * .40, Y, .285), S['steel'], 'Y', 14) for sx in (-1, 1)] + [cy(.024, .30, (sx * .475, Y, .70), S['steel'], 'Y', 14) for sx in (-1, 1)], [I, C2]) # links
bolts([((sx * x, Y + .152, z), (0, 1, 0), .026) for sx in (-1, 1) for x, z in ((.40, .285), (.475, .70))], 'galv', inst=[I, C2])
part([sweep([(-.44, Y + .20, .30), (-.44, Y + .20, .30)] if False else [(.05, -.80, .345), (.05, .80, .345)], .016, S['galv'], 8)]) # equalising stay
part(damper((0, Y + .215, .33), (0, Y + .215, .92), .034, 'damper', 'Y', .5, .05), [I, C2], dens=1.1)
part([bx((.10, .10, .10), (0, Y + .175, .935), f, .008), bx((.10, .07, .07), (0, Y + .175, .32), f, .008)], [I, C2])
# anchor link along the frame
part([sweep([(.22, Y + .14, .945), (.95, Y + .14, .945)], .024, S['yellow'], 12), lathe([(.012, -.045, 0), (.040, -.045, 0), (.044, -.040, 0), (.044, .040, 0), (.040, .045, 0), (.012, .045, 0)], 18, [cast], (.22, Y + .14, .945)), lathe([(.012, -.045, 0), (.040, -.045, 0), (.044, -.040, 0), (.044, .040, 0), (.040, .045, 0), (.012, .045, 0)], 18, [cast], (.95, Y + .14, .945)), bx((.05, .10, .09), (.99, Y + .115, .93), f, .006)], [I, C2])
# ===== clasp brakes: two blocks a wheel on hangers, beams and levers
def brake(sg):
    x = A + sg * (R + .030); a0 = 0 if sg > 0 else math.pi; o = []; ys = .872
    arc = lambda r: [(A + r * math.cos(a0 + t), R + .02 + r * math.sin(a0 + t)) for t in np.linspace(-.36, .36, 7)]
    o.append(prism(arc(R + .006) + arc(R + .052)[::-1], ys - .042, ys + .042, S['pad'], bev=.004)); o.append(prism(arc(R + .052) + arc(R + .080)[::-1], ys - .030, ys + .030, cast, bev=.005))
    xh = A + sg * (R + .10); xt = A + sg * (R + .055); o += [prism(hull((xh, .475, .030), (xt, .86, .026), n=12), ys + q - .008, ys + q + .008, cast, bev=.002) for q in (-.045, .045)]; o += [cy(.016, .13, (xh, ys, .475), S['steel'], 'Y', 10), cy(.016, .15, (xt, ys, .86), S['steel'], 'Y', 10), bx((.06, .12, .06), (xt, ys + .02, .90), f, .006)]; return o
part(brake(1), Q4, dens=.8); part(brake(-1), Q4, dens=.8)
part([sweep([(A + sg * (R + .11), -.90, .475), (A + sg * (R + .11), .90, .475)], .026, S['cast'], 10) for sg in (-1, 1)], [I, C2], dens=.7)
part([bx((.75, .016, .055), (.62, .30, .56), S['cast'], .004), bx((.014, .06, .34), (.92, .30, .60), S['cast'], .004), bx((.014, .06, .34), (.36, .30, .60), S['cast'], .004)], [I, C2], dens=.7)
# pipes, plates, stencils
part([pipe([(-1.90, Y + .092, .945), (-1.05, Y + .092, .945), (-.98, Y + .092, .925), (-.55, Y + .092, .925)], .009, S['galv'], .04), pipe([(1.90, Y - .10, .945), (.6, Y - .10, .945), (.5, .8, .985)], .010, S['galv'])], [I, C2], dens=.8)
part([bx((.13, .008, .070), (-1.25, Y + .075, .90), S['galv'], .002)], [I, C2]); part([text('LIFT HERE', .028, T(1.60, Y + .0715, .93) @ FACE_Y), text('WB 2896', .036, T(-1.62, Y + .0715, .88) @ FACE_Y)], [I, C2], dens=2.2)
part([prism(hull((1.86, 1.02, .028), (1.80, .99, .01), (1.92, .99, .01)), Y - .012, Y + .012, f, holes=[circ(1.86, 1.022, .012, 12)])], Q4, dens=.8)
if __name__ == '__main__':
    finish('icf_bogie', {'frame': [(0, 0, 0)], 'wheelset': [(A * s_, 0, R) for s_ in (-1, 1)]}, draft='draft' in sys.argv, shots=[((2.7, 3.6, 1.05), (.1, .6, .52), 35), ((-.15, 5.2, .75), (0, 1, .55), 45)])
