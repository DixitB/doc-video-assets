"""TOI-Level Crime Mystery: 'The Unlocked Door' — 18 fast-paced shots built on toi-histoire engine."""
from engine.studio import *

NAAM = 'unlocked-door-crime'
NAR = dict(lang='en-us', voice='purush', speed=1.08)
DET = dict(lang='en-us', voice='purush2', pitch=0.92, speed=1.06)
SUS = dict(lang='en-us', voice='mahila', pitch=1.05, speed=1.08)

LINES = [
    ('l1',  'At ten thirty-five PM, Meera dialed nine one one, screaming that three armed robbers broke in.', {**NAR, 'gap': .15}),
    ('m1',  'Please hurry! They tied my hands and ran downstairs!', {**SUS, 'gap': .15}),
    ('l2',  'Sirens flooded the quiet street within minutes.', {**NAR, 'gap': .30}),
    ('l3',  'Inside the study, Inspector Vikram spotted forged college notebooks and a hidden phone.', {**NAR, 'gap': .35}),
    ('l4',  'Even stranger, the front door had zero forced entry marks.', {**NAR, 'gap': .30}),
    ('l5',  'At the hospital, her father survived—and told police he saw Meera whispering to the intruder.', {**NAR, 'gap': .35}),
    ('l6',  'Two weeks later, inside Room Two, Vikram laid the key on the table.', {**NAR, 'gap': .35}),
    ('v1',  'Our cameras saw the door was unlocked. Why did you lie?', {**DET, 'gap': .18}),
    ('m2',  'I was terrified! I swear I did not know them!', {**SUS, 'gap': .18}),
    ('v2',  'Your father woke up, Meera. He heard you talking to them.', {**DET, 'gap': .25}),
    ('l7',  'Her ten-year web of lies shattered in a single second.', {**NAR, 'gap': .35}),
    ('l8',  'One unlocked door, one surviving witness, and one detective who never bought the script.', {**NAR, 'gap': .45}),
]

class Kahani(Film):
    cuts = [
        ('s1', 6.50), ('s2', 9.85), ('s3', 12.80), ('s4', 15.50), ('s5', 18.30),
        ('s6', 22.25), ('s7', 25.20), ('s8', 28.05), ('s9', 32.35), ('s10', 35.85),
        ('s11', 38.70), ('s12', 42.05), ('s13', 45.70), ('s14', 48.60), ('s15', 51.51)
    ]
    END = 51.6

    def people(s):
        return dict(
            vikram=Toon('vikram', hair='side', hair_col='#1e293b', top='coat', top_col='#334155',
                        inner='#f1f5f9', bottom='suit', bottom_col='#1e293b', mooch='chhoti',
                        shoe='#111827', acc=('pehchan',)),
            meera=Toon('meera', size=.94, hair='ponytail', hair_col='#1f1926', top='hoodie',
                       top_col='#7c3aed', trim='#f472b6', bottom='jeans', bottom_col='#1e293b',
                       lash=True, acc=('ghadi',)),
            father=Toon('father', age='boodha', hair='ganja', hair_col='#94a3b8', top='shirt',
                        top_col='#e2e8f0', bottom='suit', bottom_col='#334155', mooch='badi',
                        glasses='#33304a', shoe='#1f2937'),
            officer=Toon('officer', hair='chhote', hair_col='#261c15', top='shirt', top_col='#1d4ed8',
                         bottom='suit', bottom_col='#1e293b', hat='cap', hat_col='#1e3a8a',
                         shoe='#111827', acc=('pehchan',)),
        )

    # 1. Hook: Meera frantic on 911 call outside at night
    def s1(s, t, T, W, H):
        k = E3(t / T)
        q = {**phone(t), 'hR': dict(p=(.22, .25, 1.32), hand='hold', dir=(-.2, .1, 1), over=cheez('phone', '#38bdf8'), z='top')}
        return s.scene('sadak', (lerp((-.4, -4.5, 1.3), (.1, -3.4, 1.35), k), (0, 0, 1.15), 52), 'raat',
                       [('meera', q, face('dara', sweat=.3 + t * .2, mouth='o'), (0, 0), math.pi + .2)], W=W, H=H)

    # 2. Meera shouting into phone (tight close-up)
    def s2(s, t, T, W, H):
        m = s.mouth(s.now, 'm1')
        q = {**phone(t), 'hR': dict(p=(.22, .25, 1.32), hand='hold', dir=(-.2, .1, 1), over=cheez('phone', '#38bdf8'), z='top')}
        return s.scene('sadak', ((.2, -1.6, 1.35) + shake(t, .02), (0, 0, 1.32), 46), 'raat',
                       [('meera', q, face('rona', mouth='shout' if m > .08 else 'o', k=m, sweat=.5), (0, 0), math.pi + .15)], W=W, H=H, focus=1.6, ap=.003)

    # 3. Police sirens & patrol officer arriving on street
    def s3(s, t, T, W, H):
        k = E3(t / T)
        lt = 'khatra' if int(t * 5) % 2 == 0 else 'raat'
        return s.scene('sadak', (lerp((-2.2, -5.2, 1.6), (-1.2, -4.2, 1.4), k), (.2, .2, 1.1), 54), lt,
                       [('officer', bhaag(t * 1.4), face('gussa'), (-2.1 + 1.2 * k, .2), math.pi + 1.2),
                        ('vikram', chal(t), face('soch'), (1.4 - .6 * k, .4), math.pi - .8)], W=W, H=H)

    # 4. Inside study (kamra): Vikram inspecting desk
    def s4(s, t, T, W, H):
        k = E3(t / T)
        q = {**khada(t), 'hR': dict(p=(.32, .30, 1.05), hand='hold', dir=(.2, .3, 0), over=cheez('magnifier', '#facc15'), z='top')}
        return s.scene('kamra', (lerp((-.5, -3.2, 1.6), (.8, -2.5, 1.45), k), (1.3, 1.5, 1.05), 52), 'ghar_raat',
                       [('vikram', q, face('soch', look=(.5, .2)), (.9, 1.3), math.pi + .5)], W=W, H=H)

    # 5. Close-up on Vikram spotting clue
    def s5(s, t, T, W, H):
        q = {**soch(t), 'hR': dict(p=(.34, .32, 1.02), hand='hold', dir=(0, .2, .5), over=cheez('kagaz', '#fef3c7'), z='top')}
        im = s.scene('kamra', ((.1, -.3, 1.42), (.9, 1.3, 1.30), 46), 'ghar_raat',
                     [('vikram', q, face('hairan', brow=(.05, .25)), (.9, 1.3), math.pi + .3)], W=W, H=H, focus=1.4, ap=.003)
        return FX.pop(im, *s.px((.9, 1.3, 1.45)), t - .2, 320)

    # 6. Unlocked front door / street realization
    def s6(s, t, T, W, H):
        k = E3(t / T)
        q = {**ishara((1, .4, 0), 'R', t)}
        return s.scene('ghar', (lerp((-1.6, -3.2, 1.4), (-.8, -2.4, 1.35), k), (.4, 1.2, 1.1), 50), 'ghar_raat',
                       [('vikram', q, face('soch', brow=(0, .22)), (-.4, .4), math.pi - .6),
                        ('officer', khada(t), face('hairan'), (1.0, .6), math.pi + .5)], W=W, H=H)

    # 7. Father witness flashback (ghar_din)
    def s7(s, t, T, W, H):
        k = E3(t / T)
        return s.scene('ghar', (lerp((1.8, -3.0, 1.4), (1.1, -2.2, 1.35), k), (.2, .5, 1.2), 50), 'sapna',
                       [('father', {**baitha(t, mez=.62), 'lean': .1}, face('dard', look=(-.4, 0)), (-.8, .3), math.pi - .6),
                        ('vikram', {**baitha(t + 1, mez=.62)}, face('soch', look=(.5, 0)), (.4, .3), math.pi + .6)], W=W, H=H)

    # 8. Flashback: Meera whispering calmly
    def s8(s, t, T, W, H):
        return s.scene('sadak', ((.3, -2.9, 1.38), (.2, .2, 1.22), 48), 'sapna',
                       [('meera', {**khada(t), 'lean': .12}, face('shaitan', mouth='smirk', look=(.6, 0)), (-.4, .2), math.pi - .7),
                        ('officer', khada(t), face('normal'), (.9, .3), math.pi + .7)], W=W, H=H)

    # 9. Interrogation Room 2 establishing (ghar_raat, table at -1.4, .1)
    def s9(s, t, T, W, H):
        k = E3(t / T)
        return s.scene('ghar', (lerp((-2.8, -3.4, 1.55), (-1.4, -2.6, 1.32), k), (-1.4, .1, 1.05), 52), 'ghar_raat',
                       [('meera', {**baitha(t, mez=.62), 'desk': 1}, face('dara', look=(.6, 0), sweat=.2), (-1.95, .1), math.pi - 1.2),
                        ('vikram', {**baitha(t + 1, mez=.62), 'desk': 1, 'lean': .14}, face('gussa', look=(-.6, 0)), (-.85, .1), math.pi + 1.2)], W=W, H=H)

    # 10. Vikram confronts Meera (line v1)
    def s10(s, t, T, W, H):
        m = s.mouth(s.now, 'v1')
        q = {**baitha(t, mez=.62), 'desk': 1, 'lean': .16, 'hL': dict(p=(-.28, .32, .76), hand='point', dir=(-1, .1, .2), z='top')}
        return s.scene('ghar', ((-1.8, -2.1, 1.38), (-.85, .1, 1.15), 46), 'ghar_raat',
                       [('vikram', q, face('gussa', mouth='talk' if m > .08 else 'flat', k=m), (-.85, .1), math.pi + 1.1)], W=W, H=H, focus=1.5, ap=.003)

    # 11. Meera defends herself (line m2)
    def s11(s, t, T, W, H):
        m = s.mouth(s.now, 'm2')
        q = {**baitha(t, mez=.62), 'desk': 1, 'hR': dict(p=(.26, .28, .76), hand='open', dir=(.5, .2, .3), z='top')}
        return s.scene('ghar', ((-.9, -2.1, 1.38), (-1.95, .1, 1.15), 46), 'ghar_raat',
                       [('meera', q, face('dara', mouth='shout' if m > .08 else 'wavy', k=m, sweat=.4 + t * .2), (-1.95, .1), math.pi - 1.1)], W=W, H=H, focus=1.5, ap=.003)

    # 12. Vikram drops the bombshell (line v2)
    def s12(s, t, T, W, H):
        m = s.mouth(s.now, 'v2')
        q = {**baitha(t, mez=.62), 'desk': 1, 'lean': .20}
        return s.scene('ghar', ((-1.6, -1.85, 1.35), (-.85, .1, 1.18), 44), 'ghar_raat',
                       [('vikram', q, face('ghamand', eyes='half', mouth='talk' if m > .08 else 'smirk', k=m), (-.85, .1), math.pi + 1.0)], W=W, H=H, focus=1.4, ap=.003)

    # 13. Meera's shock / collapse (pop!)
    def s13(s, t, T, W, H):
        q = {**baitha(t, mez=.62), 'desk': 1, 'sir': 1.15, 'hL': dict(p=(-.24, .24, .78), hand='open', z='top'), 'hR': dict(p=(.24, .24, .78), hand='open', z='top')}
        im = s.scene('ghar', ((-1.0, -1.85, 1.35) + shake(t, .04), (-1.95, .1, 1.18), 44), 'ghar_raat',
                     [('meera', q, face('hairan', eyes='wide', mouth='o', sweat=.8, stretch=.06 * math.exp(-5 * t)), (-1.95, .1), math.pi - 1.0)], W=W, H=H)
        return FX.pop(im, *s.px((-1.95, .1, 1.25)), t - .1, 420)

    # 14. Handcuff / escort out to street
    def s14(s, t, T, W, H):
        k = E3(t / T)
        return s.scene('sadak', (lerp((-1.8, -4.4, 1.45), (-.6, -3.6, 1.35), k), (0, 0, 1.15), 52), 'raat',
                       [('meera', chal(t), face('dukhi', look=(0, .5)), (-1.2 + 1.4 * k, 0), math.pi + 1.2),
                        ('officer', chal(t + .3), face('normal'), (-1.8 + 1.4 * k, .2), math.pi + 1.2)], W=W, H=H)

    # 15. Final hero walk-off by Inspector Vikram (morning light)
    def s15(s, t, T, W, H):
        k = E3(t / T)
        return s.scene('sadak', (lerp((-.4, -3.8, 1.35), (.2, -2.8, 1.40), k), (0, .2, 1.25), 50), 'subah',
                       [('vikram', khada(t), face('shant', blink=blink(t)), (0, .2), math.pi - .15)], W=W, H=H)

MUSIC = dict(raag='todi', sa=48, tempo=112, seed=NAAM)
def music(M):
    M.bed('tanav', 0, 12.8, .35, .65)
    M.bed('rahasya', 12.8, 28.0, .4, .75)
    M.bed('tanav', 28.0, 42.0, .5, .85)
    M.bed('jeet', 42.0, 51.5, .45, .7)

def sound(A):
    A.amb('wind-2', 0, 12.8, .06)
    A.whoosh(0.1, .35, 300, 1800, .5, .25)
    A.amb('crickets-1', 12.8, 42.0, .04)
    A.heart(28.0, 42.0, 80, 120, .30)
    A('pop-1', 42.15, .6, 0, .5)
