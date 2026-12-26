"""Uheldsgenerator: træk 3-5 ting med styresystemets tilfældighed.

Uvægtet og uden gentagelser i samme træk. Ingen model, intet netværk, kun stdlib.
"""
import argparse
import secrets
import sys

GRUNDSTOFFER = """hydrogen helium lithium beryllium bor kulstof nitrogen oxygen fluor neon
natrium magnesium aluminium silicium fosfor svovl klor argon kalium calcium scandium titan
vanadium krom mangan jern kobolt nikkel kobber zink gallium germanium arsen selen brom krypton
rubidium strontium yttrium zirconium niobium molybdæn technetium ruthenium rhodium palladium
sølv cadmium indium tin antimon tellur jod xenon cæsium barium lanthan cerium praseodym neodym
promethium samarium europium gadolinium terbium dysprosium holmium erbium thulium ytterbium
lutetium hafnium tantal wolfram rhenium osmium iridium platin guld kviksølv thallium bly bismuth
polonium astat radon francium radium actinium thorium protactinium uran neptunium plutonium
americium curium berkelium californium einsteinium fermium mendelevium nobelium lawrencium
rutherfordium dubnium seaborgium bohrium hassium meitnerium darmstadtium roentgenium copernicium
nihonium flerovium moscovium livermorium tenness oganesson""".split()

BLANDET = [ting.strip() for ting in """
tyggegummi, paraply, brusetablet, lynlås, vækkeur, postkasse, gyngestol, sæbeboble, tandbørste, køleskab,
trappe, spejl, dørklokke, viskelæder, hængekøje, kagerulle, stearinlys, magnet, ballon, rulletrappe,
støvsuger, snekugle, legoklods, badekar, frimærke, lommelygte, trampolin, elastik, brødrister, myggenet,
blæksprutte, muldvarp, edderkoppespind, ildflue, dovendyr, flagermus, regnorm, pindsvin, kamæleon, myretue,
svamp, tang, mælkebøtte, kaktus, birkebark, frøkapsel, mos, honning, koral, fjer,
tåge, tidevand, ekko, regnbue, lavine, istap, torden, skygge, kviksand, nordlys,
Java, HTML, PDF, regneark, captcha, stregkode, podcast, GPS, printerkø, autokorrektur,
adgangskode, 3D-print, chatbot, backup, notifikation, blockchain, QR-kode, webcam, søgefelt, papirkurven,
fyrmester, tandlæge, bibliotekar, tryllekunstner, skraldemand, jordemoder, urmager, fodbolddommer, bedemand, biavler,
savn, kedsomhed, jalousi, generthed, hikke, nysgerrighed, dårlig samvittighed, latteranfald, søvngængeri, hjemve,
kø i supermarkedet, forældremøde, flytning, fødselsdagssang, skattebrev, venteværelse, polterabend, byttehandel, gemmeleg, generalforsamling,
opera, strikning, graffiti, haiku, origami, tango, dukketeater, korsang, tatovering, stumfilm,
lakrids, surdej, sennep, sodavand, lim, beton, filt, gelé, voks, glasskår,
kompas, sejlskib, elevator, rundkørsel, karrusel, ubåd, svævebane, løbehjul, luftballon, toldbod
""".split(',')]

KATALOGER = {'blandet': BLANDET, 'grundstoffer': GRUNDSTOFFER}


def traek(bunke, antal):
    foerste = {}
    for ting in bunke:
        foerste.setdefault(ting.casefold(), ting)
    unikke = [ting for noegle, ting in foerste.items() if noegle]
    if not 3 <= antal <= 5:
        raise ValueError('antal skal være 3, 4 eller 5')
    if len(unikke) < antal:
        raise ValueError(f'bunken har kun {len(unikke)} forskellige ting; der skal mindst være {antal}')
    return secrets.SystemRandom().sample(unikke, antal), len(unikke)


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding='utf-8')
    parser = argparse.ArgumentParser(description='Træk 3-5 helt tilfældige ting.')
    parser.add_argument('katalog', nargs='?', choices=sorted(KATALOGER), default='blandet')
    parser.add_argument('--antal', type=int, default=3)
    parser.add_argument('--fra', help='din egen bunke, adskilt af komma')
    args = parser.parse_args()
    bunke = [t.strip() for t in args.fra.split(',')] if args.fra is not None else KATALOGER[args.katalog]
    try:
        trukket, stoerrelse = traek(bunke, args.antal)
    except ValueError as fejl:
        parser.error(str(fejl))
    print(' + '.join(trukket))
    print(f'({args.antal} trukket tilfældigt blandt {stoerrelse})')


if __name__ == '__main__':
    main()
