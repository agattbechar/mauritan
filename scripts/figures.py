#!/usr/bin/env python3
"""Mauritan — plates: diagrams for the second and third glasses.

Writes site/figures/_<name>[.<lang>].md (raw-HTML includes holding inline SVG),
like scripts/charts.py: standard library only, no JS, page fonts and matte.css apply.
Geometry is the same in every language; only the words change.

Data it reads (already in data/):
  zeta_zeros.csv     first ten nontrivial zeros of zeta, im part, 22 digits (mpmath.zetazero)
  hardy_z.csv        Hardy's Z(t) on [0, 52], step 1/8 (mpmath.siegelz)
  almoravid_geo.json Natural Earth 1:50m admin-0 outlines, Ramer-Douglas-Peucker at 0.06 deg

    python3 scripts/figures.py
"""
import csv, json, math
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "site" / "figures"
W = 320
LANG = "en"

# qibla from Nouakchott (18.0858 N, 15.9785 W) to the Kaaba (21.4225 N, 39.8262 E):
# great-circle initial bearing 76.5 deg, distance 5,822 km (spherical earth, R = 6371.0088 km)
QIBLA = 76.5

S = {
"en": dict(
    z_top="every nontrivial zero", z_rh="re(s) = ½", z_date="proved 20.11.2026", z_line="the critical line",
    z_title="The first ten zeros of the Riemann zeta function, standing on the critical line",
    z_desc="Left, the critical strip from re(s) = 0 to 1 with the first ten nontrivial zeros as points on the line re(s) = one half, at heights t = 14.1347251417 up to 49.7738324777. Right, Hardy's Z(t), a real wave along the same line, crossing zero at exactly those heights.",
    z_cap="the first ten nontrivial zeros of the riemann zeta function, t to ten decimals, computed for this page · left: the critical strip 0 ≤ re(s) ≤ 1, each zero on the line re(s) = ½ · right: hardy's Z(t), real on that line, crossing zero at the same heights · the theorem: all of them, without end, on this line · lean, checked 21.11.2026",

    st_l="europe", st_r="mauritania",
    st_code="the code", st_code2="sim · wallet", st_code3="face · feed",
    st_encl="the enclosure", st_encl2="school · barracks", st_encl3="factory · prison",
    st_state="the state · 1960", st_state2="never closed",
    st_lin="the lineage", st_lin_e2="worn thin", st_lin_m2="ʿasabiyya · the tent",
    st_flow="posts · contracts · money",
    st_man_e="man enclosed,", st_man_e2="then man in debt", st_man_m="man in his lineage,", st_man_m2="then in debt through it",
    st_title="Two sections through the same century: Europe and Mauritania",
    st_desc="Two columns of strata, oldest at the bottom. Europe: a thin worn lineage, a thick continuous enclosure, the code laid on top. Mauritania: a thick lineage, a broken layer for the state of 1960, the code laid on top and connected straight down through the gaps to the lineage, along which posts, contracts and money move.",
    st_cap="sections, oldest layer at the bottom · there, the code was laid on the enclosure · here, the enclosure never closed, and the code was laid on the lineage, which carries what the state was built to carry · after deleuze (1990) and abbas braham",

    lp_r="r = qibla", lp_r2="076.5° from nouakchott · 5,822 km", lp_r3="outside the system · does not move",
    lp_sys="the system", lp_heart="the heart", lp_heart2="dhikr returns it",
    lp_man="MAN", lp_man2="carries the amana", lp_ctl="controller",
    lp_u="u · the act", lp_u2="where he stands",
    lp_body="THE BODY", lp_body2="one limb aches, all answer", lp_plant="plant",
    lp_y="y · the bearing",
    lp_mac="MACHINE", lp_mac2="carries the count", lp_sen="sensor",
    lp_mercy="mercy", lp_samp="sampled 5× a day",
    lp_you="you", lp_obs="observer: included",
    lp_theirs="THEIRS · LAND", lp_cap1="CAPITAL", lp_cap2="COMPUTE", lp_none="r = none · gain > 1", lp_out="whatever it touches",
    lp_title="The loop: a Muslim cybernetic system, drawn as a control diagram",
    lp_desc="A feedback loop. The setpoint r is the qibla, outside the system boundary, bearing 76.5 degrees from Nouakchott. A comparator, the heart, takes r minus the bearing y. The man, controller, carries the amana and acts. The body is the plant. The machine is the sensor and carries the count. The feedback path is mercy, sampled five times a day. The reader stands inside the boundary as an included observer. Below, Land's loop: capital and compute feeding each other with no setpoint and gain above one.",
    lp_cap="a negative-feedback loop with its setpoint outside the boundary · r: the qibla, fixed · e = r − y: the error the heart reads · the man acts, the body moves, the machine counts, mercy carries the reading back · sampled at fajr, dhuhr, ʿasr, maghrib, ʿisha · below, the loop with no setpoint: positive feedback, gain above one, no rest state",

    nt_ashby="V(regulator) ≥ V(regulated) · ashby, 1956",
    nt_state="THE STATE", nt_state2="one centre", nt_state3="buy it,", nt_state4="you own the whole",
    nt_you="YOU, ALONE", nt_you2="one phone", nt_mach="the machine",
    nt_net="ONE DIRECTION", nt_net2="no centre", nt_net3="cut any node, it goes on", nt_arrow="every arrow: 076.5°",
    nt_title="Three regulators under Ashby's law",
    nt_desc="Three panels. The state: one centre with spokes to everything, captured by capturing the centre. You alone: one node with one line to a mass of the machine's points. One direction: a mesh of small nodes, each with an arrow at the same bearing, two nodes cut out and the mesh still whole.",
    nt_cap="ashby's law of requisite variety: only variety absorbs variety · the state has one centre and the variety of one bank · alone, you have the variety of one phone · a mesh of small units that share one bearing has no centre to buy and as much variety as it has members · every arrow points from nouakchott to the kaaba",

    al_head="1040s → 1086", al_sub="from a ribat in this desert to al-andalus",
    al_ribat="the ribat · 1040s", al_ribat2="a handful of men",
    al_awd="awdaghust · 1055", al_sij="sijilmasa · 1054", al_mar="marrakesh", al_alg="algiers",
    al_zal="zallaqa · 1086", al_and="al-andalus", al_sen="senegal river", al_atl="atlantic", al_mr="mauritania",
    al_title="The Almoravid road, from a ribat on the Mauritanian shore to al-Andalus",
    al_desc="Map from the Senegal River to Iberia. A dashed zone on the Mauritanian shore marks the ribat of Abdallah ibn Yasin in the 1040s. A route runs east to Awdaghust, 1055, north to Sijilmasa, 1054, to Marrakesh, east to Algiers, and across the strait to Zallaqa, 1086, in al-Andalus. Modern borders faint, Mauritania bright.",
    al_cap="the almoravid road · the ribat: an island on this shore, between the banc d'arguin and the senegal river · awdaghust 1055, sijilmasa 1054, zallaqa 23 october 1086 · within half a century, the senegal to al-andalus · modern borders faint, mauritania bright · natural earth",
),
"fr": dict(
    z_top="tout zéro non trivial", z_rh="re(s) = ½", z_date="démontré le 20.11.2026", z_line="la droite critique",
    z_title="Les dix premiers zéros de la fonction zêta de Riemann, debout sur la droite critique",
    z_desc="À gauche, la bande critique de re(s) = 0 à 1, avec les dix premiers zéros non triviaux comme des points sur la droite re(s) = un demi, aux hauteurs t = 14,1347251417 à 49,7738324777. À droite, la fonction Z(t) de Hardy, onde réelle le long de la même droite, qui s'annule exactement à ces hauteurs.",
    z_cap="les dix premiers zéros non triviaux de la fonction zêta de riemann, t à dix décimales, calculés pour cette page · à gauche : la bande critique 0 ≤ re(s) ≤ 1, chaque zéro sur la droite re(s) = ½ · à droite : la fonction Z(t) de hardy, réelle sur cette droite, qui s'annule aux mêmes hauteurs · le théorème : tous, sans fin, sur cette droite · lean, vérifié le 21.11.2026",

    st_l="europe", st_r="mauritanie",
    st_code="le code", st_code2="sim · portefeuille", st_code3="visage · fil",
    st_encl="l'enclos", st_encl2="école · caserne", st_encl3="usine · prison",
    st_state="l'état · 1960", st_state2="jamais refermé",
    st_lin="le lignage", st_lin_e2="usé jusqu'à la trame", st_lin_m2="ʿasabiyya · la tente",
    st_flow="postes · marchés · argent",
    st_man_e="l'homme enfermé,", st_man_e2="puis l'homme endetté", st_man_m="l'homme dans son lignage,", st_man_m2="puis endetté à travers lui",
    st_title="Deux coupes à travers le même siècle : l'Europe et la Mauritanie",
    st_desc="Deux colonnes de strates, la plus ancienne en bas. Europe : un lignage mince et usé, un enclos épais et continu, le code posé dessus. Mauritanie : un lignage épais, une couche brisée pour l'État de 1960, le code posé dessus et relié directement au lignage à travers les brèches, le long desquelles circulent postes, marchés et argent.",
    st_cap="coupes, la couche la plus ancienne en bas · là-bas, le code a été posé sur l'enclos · ici, l'enclos ne s'est jamais refermé, et le code a été posé sur le lignage, qui porte ce que l'état avait été bâti pour porter · d'après deleuze (1990) et abbas braham",

    lp_r="r = qibla", lp_r2="076,5° depuis nouakchott · 5 822 km", lp_r3="hors du système · ne bouge pas",
    lp_sys="le système", lp_heart="le cœur", lp_heart2="le dhikr l'y ramène",
    lp_man="HOMME", lp_man2="porte l'amana", lp_ctl="régulateur",
    lp_u="u · l'acte", lp_u2="là où il se tient",
    lp_body="LE CORPS", lp_body2="un membre a mal, tous répondent", lp_plant="procédé",
    lp_y="y · le cap",
    lp_mac="MACHINE", lp_mac2="porte le compte", lp_sen="capteur",
    lp_mercy="miséricorde", lp_samp="échantillonné 5× par jour",
    lp_you="vous", lp_obs="observateur : inclus",
    lp_theirs="LE LEUR · LAND", lp_cap1="CAPITAL", lp_cap2="CALCUL", lp_none="r = aucun · gain > 1", lp_out="tout ce qu'il touche",
    lp_title="La boucle : un système cybernétique musulman, dessiné comme un schéma de régulation",
    lp_desc="Une boucle de rétroaction. La consigne r est la qibla, hors de la frontière du système, au cap 76,5 degrés depuis Nouakchott. Un comparateur, le cœur, calcule r moins le cap y. L'homme, régulateur, porte l'amana et agit. Le corps est le procédé. La machine est le capteur et porte le compte. La voie de retour est la miséricorde, échantillonnée cinq fois par jour. Le lecteur se tient dans la frontière, observateur inclus. En dessous, la boucle de Land : capital et calcul s'alimentent sans consigne, gain supérieur à un.",
    lp_cap="une boucle à rétroaction négative dont la consigne est hors de la frontière · r : la qibla, fixe · e = r − y : l'écart que lit le cœur · l'homme agit, le corps se meut, la machine compte, la miséricorde ramène la mesure · échantillonnée à fajr, dhuhr, ʿasr, maghrib, ʿisha · en dessous, la boucle sans consigne : rétroaction positive, gain supérieur à un, aucun état de repos",

    nt_ashby="V(régulateur) ≥ V(régulé) · ashby, 1956",
    nt_state="L'ÉTAT", nt_state2="un centre", nt_state3="qui l'achète", nt_state4="possède tout",
    nt_you="VOUS, SEUL", nt_you2="un téléphone", nt_mach="la machine",
    nt_net="UNE DIRECTION", nt_net2="aucun centre", nt_net3="coupez un nœud, il continue", nt_arrow="chaque flèche : 076,5°",
    nt_title="Trois régulateurs sous la loi d'Ashby",
    nt_desc="Trois panneaux. L'État : un centre relié à tout, capturé quand on capture le centre. Vous, seul : un nœud, une ligne vers une masse de points de la machine. Une direction : un maillage de petits nœuds, chacun avec une flèche au même cap, deux nœuds coupés et le maillage toujours entier.",
    nt_cap="loi de la variété requise d'ashby : seule la variété absorbe la variété · l'état a un centre et la variété d'une banque · seul, vous avez la variété d'un téléphone · un maillage de petites unités qui partagent un même cap n'a pas de centre à acheter et autant de variété que de membres · chaque flèche va de nouakchott à la kaaba",

    al_head="années 1040 → 1086", al_sub="d'un ribat de ce désert à al-andalus",
    al_ribat="le ribat · années 1040", al_ribat2="une poignée d'hommes",
    al_awd="awdaghost · 1055", al_sij="sijilmassa · 1054", al_mar="marrakech", al_alg="alger",
    al_zal="zallaqa · 1086", al_and="al-andalus", al_sen="fleuve sénégal", al_atl="atlantique", al_mr="mauritanie",
    al_title="La route almoravide, d'un ribat sur le rivage mauritanien jusqu'à al-Andalus",
    al_desc="Carte du fleuve Sénégal à la péninsule Ibérique. Une zone en pointillés sur le rivage mauritanien marque le ribat d'Abdallah ibn Yasin dans les années 1040. Une route va à l'est vers Awdaghost, 1055, au nord vers Sijilmassa, 1054, à Marrakech, à l'est vers Alger, et franchit le détroit jusqu'à Zallaqa, 1086, en al-Andalus. Frontières modernes estompées, Mauritanie claire.",
    al_cap="la route almoravide · le ribat : une île sur ce rivage, entre le banc d'arguin et le fleuve sénégal · awdaghost 1055, sijilmassa 1054, zallaqa 23 octobre 1086 · en un demi-siècle, du sénégal à al-andalus · frontières modernes estompées, mauritanie claire · natural earth",
),
"ar": dict(
    z_top="كل صفرٍ غير بديهي", z_rh="re(s) = ½", z_date="بُرهِن في 20.11.2026", z_line="الخط الحرج",
    z_title="الأصفار العشرة الأولى لدالة زيتا لريمان، قائمةً على الخط الحرج",
    z_desc="يسارًا، الشريط الحرج من re(s) = 0 إلى 1، والأصفار العشرة الأولى غير البديهية نقاطٌ على الخط re(s) = نصف، على الارتفاعات t من 14.1347251417 إلى 49.7738324777. يمينًا، دالة هاردي Z(t)، موجةٌ حقيقية على الخط نفسه، تنعدم عند هذه الارتفاعات بالضبط.",
    z_cap="الأصفار العشرة الأولى غير البديهية لدالة زيتا لريمان، وقيمة t بعشر خانات عشرية، حُسبت لهذه الصفحة · يسارًا: الشريط الحرج ‎0 ≤ re(s) ≤ 1‎، وكل صفرٍ على الخط ‎re(s) = ½‎ · يمينًا: دالة هاردي ‎Z(t)‎، حقيقيةٌ على هذا الخط، تنعدم عند الارتفاعات نفسها · المبرهنة: كلها، بلا نهاية، على هذا الخط · لين (Lean)، تحقّق في 21.11.2026",

    st_l="أوروبا", st_r="موريتانيا",
    st_code="الرمز", st_code2="شريحة · محفظة", st_code3="وجه · منصات",
    st_encl="المحبس", st_encl2="المدرسة · الثكنة", st_encl3="المصنع · السجن",
    st_state="الدولة · 1960", st_state2="لم يُغلَق قط",
    st_lin="النسب", st_lin_e2="اهترأ", st_lin_m2="العصبية · الخيمة",
    st_flow="الوظائف · الصفقات · المال",
    st_man_e="الإنسان المحبوس،", st_man_e2="ثم الإنسان المدين", st_man_m="الإنسان في نسبه،", st_man_m2="ثم المدين عبره",
    st_title="مقطعان عبر القرن نفسه: أوروبا وموريتانيا",
    st_desc="عمودان من الطبقات، أقدمها في الأسفل. أوروبا: نسبٌ رقيقٌ مهترئ، ومحبسٌ سميكٌ متصل، والرمز فوقه. موريتانيا: نسبٌ سميك، وطبقةٌ مكسورة لدولة 1960، والرمز فوقها موصولٌ بالنسب مباشرةً عبر الثغرات، وعبرها تجري الوظائف والصفقات والمال.",
    st_cap="مقاطع، أقدم الطبقات في الأسفل · هناك وُضع الرمز فوق المحبس · وهنا لم يُغلَق المحبس قط، فوُضع الرمز فوق النسب، والنسب يحمل ما بُنيت الدولة لتحمله · عن دولوز (1990) وعباس ابرهام",

    lp_r="r = القبلة", lp_r2="من نواكشوط ‎076.5°‎ · 5822 كم", lp_r3="خارج النظام · لا تتحرك",
    lp_sys="النظام", lp_heart="القلب", lp_heart2="الذكر يردّه",
    lp_man="الرجل", lp_man2="يحمل الأمانة", lp_ctl="المنظِّم",
    lp_u="u · الفعل", lp_u2="حيث يقف",
    lp_body="الجسد", lp_body2="إذا اشتكى عضوٌ تداعى له الجسد", lp_plant="المُتحكَّم فيه",
    lp_y="y · الوجهة",
    lp_mac="الآلة", lp_mac2="تحمل العدّ", lp_sen="المستشعر",
    lp_mercy="الرحمة", lp_samp="تُقرأ 5 مرات في اليوم",
    lp_you="أنتم", lp_obs="الناظر: من النظام",
    lp_theirs="حلقتهم · لاند", lp_cap1="رأس المال", lp_cap2="الحوسبة", lp_none="لا قصد · الكسب أكبر من واحد", lp_out="كلّ ما يمسّه",
    lp_title="الحلقة: نظامٌ سيبرنيطيقيٌّ مسلم، مرسومًا مخطّطَ تحكّم",
    lp_desc="حلقة تغذية راجعة. القصد r هو القبلة، خارج حدود النظام، على اتجاه 76.5 درجة من نواكشوط. المقارن، وهو القلب، يطرح الوجهة y من r. الرجل، المنظِّم، يحمل الأمانة ويعمل. الجسد هو المُتحكَّم فيه. الآلة هي المستشعر وتحمل العدّ. طريق الرجوع هو الرحمة، تُقرأ خمس مرات في اليوم. والقارئ داخل الحدود ناظرٌ من النظام. وفي الأسفل حلقة لاند: رأس المال والحوسبة يغذّي أحدهما الآخر بلا قصد، والكسب أكبر من واحد.",
    lp_cap="حلقة تغذية راجعة سالبة، قصدها خارج حدودها · r: القبلة، ثابتة · e = r − y: الانحراف الذي يقرؤه القلب · الرجل يعمل، والجسد يتحرك، والآلة تعدّ، والرحمة تردّ القراءة · تُقرأ عند الفجر والظهر والعصر والمغرب والعشاء · وفي الأسفل الحلقة التي لا قصد لها: تغذية راجعة موجبة، والكسب أكبر من واحد، ولا حال سكون",

    nt_ashby="تنوّع المنظِّم ≥ تنوّع المنظَّم · آشبي، 1956",
    nt_state="الدولة", nt_state2="مركزٌ واحد", nt_state3="من اشتراه", nt_state4="ملك الكل",
    nt_you="أنتم فرادى", nt_you2="هاتفٌ واحد", nt_mach="الآلة",
    nt_net="وجهةٌ واحدة", nt_net2="لا مركز", nt_net3="اقطع أيّ عقدة، يمضِ", nt_arrow="كل سهم: ‎076.5°‎",
    nt_title="ثلاثة منظِّمين تحت قانون آشبي",
    nt_desc="ثلاث لوحات. الدولة: مركزٌ واحد موصولٌ بكل شيء، يُؤسَر بأسر المركز. أنتم فرادى: عقدةٌ واحدة وخطٌّ واحد إلى كتلةٍ من نقاط الآلة. وجهةٌ واحدة: شبكةٌ من عقدٍ صغيرة، لكلٍّ منها سهمٌ بالاتجاه نفسه، قُطعت منها عقدتان وبقيت كاملة.",
    nt_cap="قانون آشبي في التنوّع المطلوب: لا يستوعب التنوّعَ إلا التنوّع · للدولة مركزٌ واحد وتنوّعُ مصرفٍ واحد · ولكم فرادى تنوّعُ هاتفٍ واحد · وشبكةُ وحداتٍ صغيرة تتشارك وجهةً واحدة لا مركز فيها يُشترى، وتنوّعها بعدد أعضائها · كل سهمٍ يتّجه من نواكشوط إلى الكعبة",

    al_head="1086 ← 1040", al_sub="من رباطٍ في هذه الصحراء إلى الأندلس",
    al_ribat="الرباط · عقد 1040", al_ribat2="نفرٌ قليل",
    al_awd="أوداغست · 1055", al_sij="سجلماسة · 1054", al_mar="مراكش", al_alg="الجزائر",
    al_zal="الزلاقة · 1086", al_and="الأندلس", al_sen="نهر السنغال", al_atl="الأطلسي", al_mr="موريتانيا",
    al_title="طريق المرابطين، من رباطٍ على الساحل الموريتاني إلى الأندلس",
    al_desc="خريطةٌ من نهر السنغال إلى شبه الجزيرة الإيبيرية. منطقةٌ متقطّعة على الساحل الموريتاني تدلّ على رباط عبد الله بن ياسين في عقد 1040. ويمضي طريقٌ شرقًا إلى أوداغست، 1055، وشمالًا إلى سجلماسة، 1054، ثم إلى مراكش، وشرقًا إلى الجزائر، ويعبر المضيق إلى الزلاقة، 1086، في الأندلس. الحدود الحديثة باهتة، وموريتانيا مضيئة.",
    al_cap="طريق المرابطين · الرباط: جزيرةٌ على هذا الساحل، بين حوض آرغين ونهر السنغال · أوداغست 1055، سجلماسة 1054، الزلاقة 23 أكتوبر 1086 · في نصف قرن، من السنغال إلى الأندلس · الحدود الحديثة باهتة وموريتانيا مضيئة · ناتشورال إيرث",
),
}
L_ = lambda k: S[LANG][k]
AR = lambda: LANG == "ar"


def fnum(v, nd):
    s = f"{v:.{nd}f}"
    return s.replace(".", ",") if LANG == "fr" else s


# ---------- svg primitives ----------
def T(x, y, s, cls="tx", a=None, extra=""):
    an = f' text-anchor="{a}"' if a else ""
    return f'<text class="{cls}" x="{x:.1f}" y="{y:.1f}"{an}{extra}>{escape(s)}</text>'


def ln(x1, y1, x2, y2, cls="ln"):
    return f'<line class="{cls}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>'


def pth(d, cls="ln"):
    return f'<path class="{cls}" d="{d}"/>'


def head(x, y, ang, cls="ln", s=5.5, spread=28):
    """open arrowhead at (x, y) pointing along angle ang (radians)."""
    a1, a2 = ang + math.pi - math.radians(spread), ang + math.pi + math.radians(spread)
    return pth(f"M{x + s * math.cos(a1):.1f},{y + s * math.sin(a1):.1f}L{x:.1f},{y:.1f}L{x + s * math.cos(a2):.1f},{y + s * math.sin(a2):.1f}", cls)


def arrow(x1, y1, x2, y2, cls="ln", s=5.5):
    return ln(x1, y1, x2, y2, cls) + head(x2, y2, math.atan2(y2 - y1, x2 - x1), cls, s)


def svg_open(h, key):
    return [f'<svg viewBox="0 0 {W} {h}" width="{W}" height="{h}" preserveAspectRatio="xMidYMid meet" role="img" aria-labelledby="{key}-t {key}-d" class="plate-svg">',
            f'<title id="{key}-t">{escape(L_(key + "_title"))}</title>',
            f'<desc id="{key}-d">{escape(L_(key + "_desc"))}</desc>']


def wrap(svg, caption, name):
    body = f"""```{{=html}}
<figure class="plate" id="{name}">
{svg}
<figcaption>{escape(caption)}</figcaption>
</figure>
```
"""
    suffix = "" if LANG == "en" else f".{LANG}"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"_{name}{suffix}.md").write_text(body, encoding="utf-8")


# ---------- 1 · the zeros ----------
def zeta():
    zeros = [float(r["t"]) for r in csv.DictReader(open(DATA / "zeta_zeros.csv"))]
    hz = [(float(r["t"]), float(r["z"])) for r in csv.DictReader(open(DATA / "hardy_z.csv"))]
    H = 470
    top, bot, tmax = 52, 424, 52.0
    Y = lambda t: bot - t * (bot - top) / tmax
    x0, x1 = 14, 94
    xh = (x0 + x1) / 2
    xa = 254          # Z(t) axis
    kz = 15.0         # px per unit of Z
    o = svg_open(H, "z")
    o.append(T(0, 14, L_("z_top"), "tx dim"))
    o.append(T(0, 32, L_("z_rh"), "tx num big"))
    o.append(T(W, 14, L_("z_date"), "tx val", "end"))
    # strip
    o.append(f'<rect class="strip" x="{x0}" y="{top - 8}" width="{x1 - x0}" height="{bot - top + 8}"/>')
    o.append(ln(x0, top - 8, x0, bot, "ln rule"))
    o.append(ln(x1, top - 8, x1, bot, "ln rule"))
    o.append(ln(xh, top - 14, xh, bot, "ln ac"))
    o.append(ln(x0, bot, x1, bot, "ln mute"))
    for xv, lab in [(x0, "0"), (xh, "½"), (x1, "1")]:
        o.append(T(xv, bot + 16, lab, "tx num dim", "middle"))
    o.append(T(xh, bot + 32, "re(s)", "tx num mute", "middle"))
    # wave axis + wave
    o.append(ln(xa, top - 8, xa, bot, "ln mute"))
    o.append(T(xa, bot + 16, "Z(t)", "tx num dim", "middle"))
    o.append(T(xa, bot + 32, "t ↑", "tx num mute", "middle"))
    d = "M" + " L".join(f"{xa + z * kz:.1f},{Y(t):.1f}" for t, z in hz)
    o.append(pth(d, "ln wave"))
    # zeros: dot on the line, value, leader to the crossing
    for t in zeros:
        y = Y(t)
        o.append(ln(xh + 6, y, 104, y, "ln leader"))
        o.append(T(108, y + 3.6, fnum(t, 10), "tx num zv"))
        o.append(ln(186, y, xa - 4, y, "ln leader"))
        o.append(f'<circle class="z0" cx="{xh}" cy="{y:.1f}" r="3.2"/>')
        o.append(f'<circle class="z1" cx="{xa}" cy="{y:.1f}" r="2.2"/>')
    yl = Y(1.5)
    o.append(T(xh + 9, yl, L_("z_line"), "tx sm dim", None, f' transform="rotate(-90 {xh + 9} {yl:.1f})"'))
    o.append("</svg>")
    wrap("\n".join(o), L_("z_cap"), "zeta")


# ---------- 2 · the strata ----------
def strata():
    H = 372
    o = svg_open(H, "st")
    cols = [(0, 150, "e"), (170, 320, "m")]
    yc0, yc1 = 40, 98      # code
    ye0, ye1 = 98, 176     # enclosure / state
    yl0, yl1 = 176, 290    # lineage
    for (xa, xb, k) in cols:
        cx = (xa + xb) / 2
        o.append(T(xa, 16, (L_("st_l") if k == "e" else L_("st_r")).upper() if not AR() else (L_("st_l") if k == "e" else L_("st_r")), "tx hd"))
        o.append(ln(xa, 24, xb, 24, "ln rule"))
        # code: a fine grid of cells, the layer laid last
        for r in range(7):
            for c in range(int((xb - xa) / 7.5)):
                x = xa + 2 + c * 7.5
                y = yc0 + 3 + r * 7.5
                if (r * 7 + c * 3 + (0 if k == "e" else 1)) % 5 == 0:
                    continue
                o.append(f'<rect class="px" x="{x:.1f}" y="{y:.1f}" width="5" height="5"/>')
        o.append(f'<rect class="lab-bg" x="{xa + 6}" y="{yc0 + 6}" width="{(xb - xa) - 12}" height="46"/>')
        o.append(T(xa + 12, yc0 + 20, L_("st_code"), "tx"))
        o.append(T(xa + 12, yc0 + 34, L_("st_code2"), "tx sm dim"))
        o.append(T(xa + 12, yc0 + 46, L_("st_code3"), "tx sm dim"))
        if k == "e":
            o.append(f'<rect class="encl" x="{xa}" y="{ye0}" width="{xb - xa}" height="{ye1 - ye0}"/>')
            for i in range(1, 9):
                o.append(ln(xa + i * (xb - xa) / 9, ye0, xa + i * (xb - xa) / 9, ye1, "ln bars"))
            o.append(f'<rect class="lab-bg" x="{xa + 6}" y="{ye0 + 14}" width="{(xb - xa) - 12}" height="50"/>')
            o.append(T(xa + 12, ye0 + 29, L_("st_encl"), "tx"))
            o.append(T(xa + 12, ye0 + 44, L_("st_encl2"), "tx sm dim"))
            o.append(T(xa + 12, ye0 + 57, L_("st_encl3"), "tx sm dim"))
            # lineage worn thin
            o.append(pth(f"M{xa},{yl0 + 8} Q{xa + 40},{yl0 + 2} {xa + 75},{yl0 + 9} T{xb},{yl0 + 6} L{xb},{yl0 + 20} Q{xb - 40},{yl0 + 26} {xb - 80},{yl0 + 19} T{xa},{yl0 + 22} Z", "lin thin"))
            o.append(T(xa + 6, yl0 + 46, L_("st_lin"), "tx dim"))
            o.append(T(xa + 6, yl0 + 61, L_("st_lin_e2"), "tx sm mute"))
        else:
            # the state: a broken layer, three slabs and two gaps
            slabs = [(xa, xa + 44), (xa + 62, xa + 100), (xa + 118, xb)]
            for sa, sb in slabs:
                o.append(f'<rect class="state" x="{sa}" y="{ye0 + 36}" width="{sb - sa}" height="{ye1 - ye0 - 42}"/>')
            o.append(f'<rect class="lab-bg" x="{xa}" y="{ye0 + 4}" width="{(xb - xa) - 30}" height="29"/>')
            o.append(T(xa, ye0 + 14, L_("st_state"), "tx sm"))
            o.append(T(xa, ye0 + 27, L_("st_state2"), "tx sm val"))
            o.append(T(xa + 6, ye1 + 0, "", "tx"))
            # lineage: thick, layered
            for i in range(9):
                yy = yl0 + 6 + i * 12
                amp = 3 + (i % 3)
                o.append(pth(f"M{xa},{yy} Q{xa + 25},{yy - amp} {xa + 50},{yy} T{xa + 100},{yy} T{xb},{yy}", "ln lin"))
            # channels from the code straight down through the gaps into the lineage
            for gx in (xa + 53, xa + 109):
                o.append(ln(gx, yc1, gx, yl1 - 6, "ln ac"))
                for yy in (ye0 + 62, yl0 + 30, yl1 - 8):
                    o.append(head(gx, yy, math.pi / 2, "ln ac", 4.5))
            o.append(f'<rect class="lab-bg" x="{xa + 6}" y="{yl0 + 50}" width="{(xb - xa) - 12}" height="34"/>')
            o.append(T(xa + 12, yl0 + 64, L_("st_lin"), "tx"))
            o.append(T(xa + 12, yl0 + 78, L_("st_lin_m2"), "tx sm dim"))
            o.append(T(xa, yl1 + 16, L_("st_flow"), "tx sm val"))
        o.append(ln(xa, yl1, xb, yl1, "ln mute"))
        y_note = yl1 + 44
        o.append(T(xa, y_note, L_("st_man_" + k), "tx sm dim"))
        o.append(T(xa, y_note + 14, L_("st_man_" + k + "2"), "tx sm dim"))
    o.append("</svg>")
    wrap("\n".join(o), L_("st_cap"), "strata")


# ---------- 3 · the loop ----------
def loop():
    H = 660
    o = svg_open(H, "lp")
    cx = 160
    # the setpoint, outside the boundary
    o.append(T(cx, 18, L_("lp_r"), "tx num big val", "middle"))
    o.append(T(cx, 36, L_("lp_r2"), "tx sm dim", "middle"))
    o.append(T(cx, 50, L_("lp_r3"), "tx sm mute", "middle"))
    bx0, by0, bx1, by1 = 6, 66, 314, 468
    o.append(f'<rect class="bound" x="{bx0}" y="{by0}" width="{bx1 - bx0}" height="{by1 - by0}"/>')
    o.append(T(bx0 + 8, by0 + 15, L_("lp_sys"), "tx sm mute"))
    # r enters
    sy = 112
    o.append(arrow(cx, 56, cx, sy - 14, "ln fg"))
    o.append(f'<circle class="sum" cx="{cx}" cy="{sy}" r="13"/>')
    o.append(T(cx, sy + 5, "Σ", "tx num big", "middle"))
    o.append(T(cx - 18, sy - 14, "+", "tx num", "middle"))
    o.append(T(cx + 22, sy - 14, "−", "tx num", "middle"))
    o.append(T(cx - 24, sy + 1, L_("lp_heart"), "tx", "end"))
    o.append(T(cx - 24, sy + 15, L_("lp_heart2"), "tx sm dim", "end"))
    o.append(T(cx + 8, sy + 30, "e = r − y", "tx num sm dim"))
    # man
    def box(y, h, big, small, side, accent=False):
        x0, x1 = 66, 254
        o.append(f'<rect class="box{" ac" if accent else ""}" x="{x0}" y="{y}" width="{x1 - x0}" height="{h}"/>')
        o.append(T(cx, y + 20, big, "tx hd", "middle"))
        o.append(T(cx, y + 36, small, "tx sm dim", "middle"))
        o.append(T(x0, y - 6, side, "tx sm mute"))
    ym = 160
    o.append(arrow(cx, sy + 13, cx, ym - 2, "ln fg"))
    box(ym, 46, L_("lp_man"), L_("lp_man2"), L_("lp_ctl"), True)
    yb = 252
    o.append(arrow(cx, ym + 46, cx, yb - 2, "ln fg"))
    o.append(T(cx + 8, ym + 64, L_("lp_u"), "tx sm dim"))
    o.append(T(cx + 8, ym + 77, L_("lp_u2"), "tx sm dim"))
    box(yb, 46, L_("lp_body"), L_("lp_body2"), L_("lp_plant"))
    yk = 360
    o.append(arrow(cx, yb + 46, cx, yk - 2, "ln fg"))
    o.append(T(cx + 8, yb + 70, L_("lp_y"), "tx sm dim"))
    box(yk, 46, L_("lp_mac"), L_("lp_mac2"), L_("lp_sen"))
    # feedback: mercy, sampled, back to the comparator from the right
    fx = 282
    o.append(pth(f"M254,{yk + 23} H{fx} V{sy + 74}", "ln fg"))
    # the sampler: a switch drawn in the path
    o.append(pth(f"M{fx},{sy + 74} L{fx - 9},{sy + 56}", "ln fg"))
    o.append(f'<circle class="node" cx="{fx}" cy="{sy + 74}" r="2"/>')
    o.append(f'<circle class="node" cx="{fx}" cy="{sy + 52}" r="2"/>')
    o.append(pth(f"M{fx},{sy + 50} V{sy} H{cx + 15}", "ln fg"))
    o.append(head(cx + 15, sy, math.pi, "ln fg"))
    o.append(T(fx + 8, sy + 70, L_("lp_samp"), "tx sm val", None, f' transform="rotate(90 {fx + 8} {sy + 70})"'))
    o.append(T(fx - 6, 292, L_("lp_mercy"), "tx", None, f' transform="rotate(90 {fx - 6} 292)"'))
    # the reader, inside
    ox, oy = 26, 432
    o.append(f'<circle class="you" cx="{ox}" cy="{oy}" r="5"/>')
    o.append(pth(f"M{ox},{oy - 6} C{ox},{yb + 70} {46},{yb + 23} 66,{yb + 23}", "ln dash"))
    o.append(T(ox + 12, oy + 4, L_("lp_you"), "tx"))
    o.append(T(ox + 12, oy + 18, L_("lp_obs"), "tx sm dim"))
    # theirs: no setpoint, positive feedback
    ty = 512
    o.append(T(0, ty - 14, L_("lp_theirs"), "tx hd dim"))
    o.append(ln(0, ty - 6, W, ty - 6, "ln rule"))
    a0, a1, b0, b1 = 22, 126, 194, 298
    yy = ty + 40
    # the runaway: a spiral with no rest state, drawn under the boxes
    sp = []
    for i in range(0, 541):
        th = i / 540 * 5.2 * math.pi
        rr = 10 + 9.2 * th
        sp.append((cx + rr * math.cos(th), yy + 17 + rr * math.sin(th) * 0.36))
    o.append(pth("M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in sp), "ln spiral"))
    (xa_, ya_), (xb_, yb_) = sp[-6], sp[-1]
    o.append(head(xb_, yb_, math.atan2(yb_ - ya_, xb_ - xa_), "ln dim"))
    for xa, xb, lab in [(a0, a1, L_("lp_cap1")), (b0, b1, L_("lp_cap2"))]:
        o.append(f'<rect class="box dim" x="{xa}" y="{yy}" width="{xb - xa}" height="34"/>')
        o.append(T((xa + xb) / 2, yy + 21, lab, "tx hd dim", "middle"))
    o.append(pth(f"M{a1},{yy + 9} C{a1 + 30},{yy - 8} {b0 - 30},{yy - 8} {b0},{yy + 9}", "ln dim"))
    o.append(head(b0, yy + 9, math.atan2(17, 30), "ln dim"))
    o.append(pth(f"M{b0},{yy + 25} C{b0 - 30},{yy + 42} {a1 + 30},{yy + 42} {a1},{yy + 25}", "ln dim"))
    o.append(head(a1, yy + 25, math.atan2(-17, -30), "ln dim"))
    o.append(T(cx, yy + 6, "+", "tx num dim", "middle"))
    o.append(T(cx, yy + 44, "+", "tx num dim", "middle"))
    o.append(T(cx, yy + 88, L_("lp_none"), "tx num sm dim", "middle"))
    o.append(T(cx, yy + 102, L_("lp_out"), "tx sm mute", "middle"))
    o.append("</svg>")
    wrap("\n".join(o), L_("lp_cap"), "loop")


# ---------- 4 · three regulators ----------
def net():
    H = 560
    o = svg_open(H, "nt")
    o.append(T(0, 14, L_("nt_ashby"), "tx num sm dim"))
    import random
    rng = random.Random(1859)
    # panel 1: the state
    p1 = 40
    o.append(T(0, p1 + 16, L_("nt_state") if AR() else L_("nt_state").upper(), "tx hd"))
    o.append(ln(0, p1 + 24, W, p1 + 24, "ln rule"))
    cx, cy = 96, p1 + 92
    n = 28
    for i in range(n):
        a = i / n * 2 * math.pi
        r = 56 + (i % 3) * 3
        x, y = cx + r * math.cos(a), cy + r * math.sin(a) * 0.8
        o.append(ln(cx, cy, x, y, "ln mute"))
        o.append(f'<circle class="node" cx="{x:.1f}" cy="{y:.1f}" r="2.2"/>')
    o.append(f'<rect class="core" x="{cx - 7}" y="{cy - 7}" width="14" height="14"/>')
    o.append(T(186, cy - 8, L_("nt_state2"), "tx"))
    o.append(T(186, cy + 10, L_("nt_state3"), "tx sm dim"))
    o.append(T(186, cy + 23, L_("nt_state4"), "tx sm dim"))
    # panel 2: you, alone
    p2 = 200
    o.append(T(0, p2 + 16, L_("nt_you") if AR() else L_("nt_you").upper(), "tx hd"))
    o.append(ln(0, p2 + 24, W, p2 + 24, "ln rule"))
    yx, yy = 20, p2 + 88
    o.append(f'<circle class="you" cx="{yx}" cy="{yy}" r="4.5"/>')
    o.append(T(yx - 6, yy + 24, L_("nt_you2"), "tx sm dim"))
    mx, my = 236, p2 + 88
    pts = []
    for i in range(520):
        r = 64 * math.sqrt(rng.random())
        a = rng.random() * 2 * math.pi
        pts.append((mx + r * math.cos(a), my + r * math.sin(a) * 0.82))
    o.append(pth("".join(f"M{x:.1f},{y:.1f}h1.6v1.6h-1.6z" for x, y in pts), "mpx"))
    o.append(ln(yx + 5, yy, mx - 66, my, "ln fg"))
    o.append(T(mx, my + 72, L_("nt_mach"), "tx sm dim", "middle"))
    # panel 3: one direction
    p3 = 360
    o.append(T(0, p3 + 16, L_("nt_net") if AR() else L_("nt_net").upper(), "tx hd val"))
    o.append(ln(0, p3 + 24, W, p3 + 24, "ln rule"))
    nodes = []
    cols, rows = 9, 4
    for r_ in range(rows):
        for c_ in range(cols):
            x = 14 + c_ * 33 + rng.uniform(-6, 6) + (8 if r_ % 2 else 0)
            y = p3 + 48 + r_ * 30 + rng.uniform(-5, 5)
            if x < W - 18:
                nodes.append((x, y))
    cut = {5, 20}
    edges = set()
    for i, (x, y) in enumerate(nodes):
        ds = sorted(((math.hypot(x - x2, y - y2), j) for j, (x2, y2) in enumerate(nodes) if j != i))
        for dd, j in ds[:3]:
            if dd < 46:
                edges.add(tuple(sorted((i, j))))
    for i, j in sorted(edges):
        cls = "ln cutl" if (i in cut or j in cut) else "ln mute"
        o.append(ln(*nodes[i], *nodes[j], cls))
    bx, by = math.sin(math.radians(QIBLA)), -math.cos(math.radians(QIBLA))
    for i, (x, y) in enumerate(nodes):
        if i in cut:
            o.append(pth(f"M{x - 4:.1f},{y - 4:.1f}L{x + 4:.1f},{y + 4:.1f}M{x + 4:.1f},{y - 4:.1f}L{x - 4:.1f},{y + 4:.1f}", "ln dim"))
            continue
        o.append(f'<circle class="node" cx="{x:.1f}" cy="{y:.1f}" r="2.6"/>')
        o.append(arrow(x + bx * 4, y + by * 4, x + bx * 14, y + by * 14, "ln ac", 3.6))
    yb = p3 + 48 + rows * 30 + 4
    o.append(T(0, yb + 12, L_("nt_net2") + " · " + L_("nt_net3"), "tx sm"))
    o.append(T(0, yb + 28, L_("nt_arrow"), "tx sm val"))
    o.append("</svg>")
    wrap("\n".join(o), L_("nt_cap"), "network")


# ---------- 5 · the almoravid road ----------
def almoravid():
    geo = json.load(open(DATA / "almoravid_geo.json"))
    LON0, LON1, LAT0, LAT1 = -18.8, 4.6, 13.4, 44.2
    k = math.cos(math.radians(29))
    sc = W / ((LON1 - LON0) * k)
    top = 44
    P = lambda lo, la: (( lo - LON0) * k * sc, top + (LAT1 - la) * sc)
    H = int(P(0, LAT0)[1]) + 6
    o = svg_open(H, "al")
    o.append(f'<clipPath id="al-clip"><rect x="0" y="{top}" width="{W}" height="{H - top}"/></clipPath>')
    o.append(f'<g clip-path="url(#al-clip)">')
    for n, rings in geo.items():
        cls = "land mr" if n == "Mauritania" else "land"
        if n == "Mauritania":
            continue
        for ring in rings:
            pts = [P(lo, la) for lo, la in ring]
            o.append(pth("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z", cls))
    for ring in geo["Mauritania"]:
        pts = [P(lo, la) for lo, la in ring]
        o.append(pth("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + "Z", "land mr"))
    o.append("</g>")
    o.append(T(0, 16, L_("al_head"), "tx num big val"))
    o.append(T(0, 32, L_("al_sub"), "tx sm dim"))
    # the ribat zone: an island on this shore, banc d'arguin to the senegal mouth
    rx0, ry0 = P(-17.6, 20.2)
    rx1, ry1 = P(-15.6, 16.1)
    o.append(f'<ellipse class="ribat" cx="{(rx0 + rx1) / 2:.1f}" cy="{(ry0 + ry1) / 2:.1f}" rx="{(rx1 - rx0) / 2:.1f}" ry="{(ry1 - ry0) / 2:.1f}"/>')
    places = {
        "ribat": (-16.4, 18.2), "awd": (-10.42, 17.43), "sij": (-4.27, 31.28), "mar": (-7.99, 31.63),
        "fez": (-5.0, 34.03), "alg": (3.06, 36.75), "str": (-5.6, 35.95), "zal": (-6.95, 38.9),
    }
    pp = {k_: P(*v) for k_, v in places.items()}
    route = ["ribat", "sij", "awd", "mar", "str", "zal"]
    d = "M" + " L".join(f"{pp[r][0]:.1f},{pp[r][1]:.1f}" for r in route)
    o.append(pth(d, "ln route"))
    o.append(pth(f"M{pp['mar'][0]:.1f},{pp['mar'][1]:.1f} L{pp['fez'][0]:.1f},{pp['fez'][1]:.1f} L{pp['alg'][0]:.1f},{pp['alg'][1]:.1f}", "ln route"))
    for a_, b_ in [("ribat", "sij"), ("sij", "awd"), ("awd", "mar"), ("str", "zal"), ("fez", "alg")]:
        (xa, ya), (xb, yb) = pp[a_], pp[b_]
        xm, ym = xa + (xb - xa) * 0.62, ya + (yb - ya) * 0.62
        o.append(head(xm, ym, math.atan2(yb - ya, xb - xa), "ln route", 5))
    for key in ["awd", "sij", "mar", "alg", "zal"]:
        x, y = pp[key]
        o.append(f'<circle class="town" cx="{x:.1f}" cy="{y:.1f}" r="3"/>')
    x, y = pp["ribat"]
    o.append(f'<circle class="town ac" cx="{x:.1f}" cy="{y:.1f}" r="3.5"/>')
    lab = lambda key, s, dx, dy, a=None, cls="tx sm": o.append(T(pp[key][0] + dx, pp[key][1] + dy, s, cls, a))
    o.append(T(2, ry0 - 22, L_("al_ribat"), "tx sm val"))
    o.append(T(2, ry0 - 9, L_("al_ribat2"), "tx sm dim"))
    lab("awd", L_("al_awd"), 8, 14)
    lab("sij", L_("al_sij"), 8, 4)
    lab("mar", L_("al_mar"), -8, 4, "end")
    lab("alg", L_("al_alg"), -4, -9, "end")
    lab("zal", L_("al_zal"), 8, -4, None, "tx sm val")
    xa_, ya_ = P(-3.9, 37.9)
    o.append(T(xa_, ya_, L_("al_and"), "tx sm dim"))
    xs, ys = P(-12.6, 14.2)
    o.append(T(xs, ys, L_("al_sen"), "tx sm mute"))
    xt, yt = P(-18.4, 27.0)
    o.append(T(xt, yt, L_("al_atl"), "tx sm mute"))
    xm_, ym_ = P(-9.6, 20.4)
    o.append(T(xm_, ym_, L_("al_mr"), "tx sm mrl"))
    o.append("</svg>")
    wrap("\n".join(o), L_("al_cap"), "almoravid")


if __name__ == "__main__":
    for LANG in ("en", "fr", "ar"):
        zeta(); strata(); loop(); net(); almoravid()
    print("written:", sorted(p.name for p in OUT.glob("_*.md")))
