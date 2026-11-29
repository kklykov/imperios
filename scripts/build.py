"""Build keyframe geometries for each empire from historical-basemaps + Natural Earth.

Output: data.json  {land: geojson geometry, empires: {id: [{y, a, g}]}}
  y = year (negative = BC), a = area in thousand km2, g = geometry (2-decimal coords)
"""
import json, re, sys, os
from functools import lru_cache
import shapely
from shapely.geometry import shape, mapping, box, Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely.geometry.polygon import orient
from pyproj import Geod

geod = Geod(ellps='WGS84')
# Rutas configurables: carpeta geojson de historical-basemaps y carpeta de trabajo
HB = os.environ.get('HB_DIR', 'historical-basemaps/geojson') + '/world_{}.geojson'
W = os.environ.get('WORK_DIR', '.') + '/'


def valid(g):
    if g is None or g.is_empty:
        return g
    if not g.is_valid:
        g = shapely.make_valid(g)
    # keep polygonal parts only
    if g.geom_type == 'GeometryCollection':
        g = unary_union([p for p in g.geoms if p.geom_type in ('Polygon', 'MultiPolygon')])
    return g


@lru_cache(None)
def snap(name):
    d = json.load(open(HB.format(name)))
    out = []
    for ft in d['features']:
        try:
            g = valid(shape(ft['geometry']))
        except Exception:
            continue
        if g is None or g.is_empty:
            continue
        out.append((ft['properties'], g))
    return out


@lru_cache(None)
def countries():
    d = json.load(open(W + 'countries-50m.geojson'))
    return {ft['properties']['name']: valid(shape(ft['geometry'])) for ft in d['features']}


@lru_cache(None)
def land():
    d = json.load(open(W + 'land-50m.geojson'))
    return valid(unary_union([valid(shape(f['geometry'])) for f in d['features']]))


def H(sn, rx, field='NAME'):
    r = re.compile(rx)
    gs = [g for p, g in snap(str(sn)) if r.search(str(p.get(field)))]
    if not gs:
        raise SystemExit(f'No match {sn} {rx} {field}')
    return valid(unary_union(gs))


def N(*names):
    c = countries()
    for n in names:
        if n not in c:
            raise SystemExit('Unknown country ' + n)
    return valid(unary_union([c[n] for n in names]))


def Q(pts):
    return Polygon(pts)


def P(pts):
    return valid(land().intersection(Polygon(pts)))


def B(x0, y0, x1, y1):
    return box(x0, y0, x1, y1)


def U(*gs):
    return valid(unary_union([g for g in gs if g is not None and not g.is_empty]))


def I(a, b):
    return valid(a.intersection(b))


def D(a, *bs):
    for b in bs:
        a = valid(a.difference(b))
    return a


# ---------------------------------------------------------------- shared shapes
EGYPT_BOX = B(23, 15, 36, 31.7)
DACIA = P([(21.2, 46.3), (22.8, 47.8), (25, 47.9), (26.3, 46.5), (26, 45.4), (24.6, 44.4), (22.6, 44.3), (21.2, 44.8)])
MESOP = P([(38.5, 37.5), (43, 39.8), (45.5, 38.5), (46, 35), (48.2, 30.5), (47.3, 29.8), (44, 31), (40.5, 34.2), (38.5, 36)])
ITALY_PEN = P([(10.0, 44.2), (12.4, 44.2), (13.6, 43.6), (14.5, 42.2), (16.2, 41.9), (18.6, 40.3), (18.5, 39.6), (16.6, 37.8), (15.5, 37.8), (15.5, 39), (12.3, 41.4), (10.5, 42.9)])
ITALY_ALL = P([(6.6, 46.8), (13.8, 46.8), (14, 45.6), (12.3, 44.5), (13.7, 43.5), (16.2, 41.9), (18.6, 40.3), (16, 37.8), (15.8, 36.3), (12.1, 36.9), (8, 38.6), (8, 41.6), (9.6, 43.2), (7.5, 43.7)])
IRAQ = Q([(39, 36.8), (42.5, 37.4), (46.5, 35.8), (48.5, 30.5), (47.5, 29.6), (44.7, 29.1), (40.5, 32.2), (38.8, 34.5)])


def build():
    E = {}

    # --- Achaemenid
    A5, A4 = H('bc500', 'Achaemenid'), H('bc400', 'Achaemenid')
    MEDIA = P([(33.5, 41), (41, 41.8), (49, 42), (54, 38.8), (61, 37.5), (63, 32), (61.5, 26), (57, 25.3), (51, 27.5), (48.5, 30), (45.5, 33), (42, 36.5), (36, 37), (33.5, 38.5)])
    INDUS, THRACE = B(66.5, 20, 80, 40), B(18, 40.3, 29.0, 46)
    E['persa'] = [(-550, MEDIA), (-539, D(A5, EGYPT_BOX, INDUS, THRACE)), (-525, D(A5, INDUS, THRACE)), (-500, A5),
                  (-400, A4), (-334, A4), (-333, D(A4, B(20, 35.8, 36.5, 46))), (-332, D(A4, B(10, 15, 37.2, 46))),
                  (-331, D(A4, B(10, 15, 47.5, 46))), (-330, D(A4, B(10, 15, 54, 46)))]

    # --- Alexander
    X = H('bc323', 'Alexander')
    MAC = P([(19.3, 42.3), (23, 42.6), (26.6, 42), (26.9, 40.5), (24.5, 38.5), (24.2, 37.6), (23.6, 36.3), (21.4, 36.6), (20.6, 38.3), (19.3, 40.3)])
    E['alejandro'] = [(-336, MAC), (-334, U(MAC, I(X, B(25, 35, 31, 43)))), (-333, U(MAC, I(X, B(25, 35.5, 37, 43)))),
                      (-332, U(MAC, I(X, B(10, 15, 37.6, 43)))), (-331, U(MAC, I(X, B(10, 15, 48.5, 45)))),
                      (-330, U(MAC, I(X, B(10, 15, 61, 45)))), (-327, U(MAC, I(X, B(10, 15, 71, 48)))),
                      (-326, U(MAC, X)), (-323, U(MAC, X))]

    # --- Maurya
    MG, M3, M2 = H('bc323', 'Magadha'), H('bc300', 'Mauryan'), H('bc200', 'Mauryan')
    HEART = Q([(73, 31), (89, 27.5), (89, 21), (81, 19.5), (74, 21.5)])
    E['maurya'] = [(-322, MG), (-305, U(MG, M3)), (-298, U(MG, M3)), (-262, U(MG, M2)), (-232, U(MG, M2)),
                   (-205, I(U(MG, M2), HEART)), (-185, I(U(MG, M2), HEART))]

    # --- Rome
    RE1 = H('bc1', 'Roman Empire|Judea', 'NAME')
    R100 = H('100', '^Roman Empire$')
    R200 = H('200', '^Roman Empire$')
    R300 = H('300', '^Rome \\(')
    W400 = H('400', '^Western Roman')
    BRIT = B(-11, 49.8, 2, 60)
    GAUL = B(-11, 42.8, 8.2, 60)
    PALM = U(B(30, 22, 50, 37.5), B(24, 22, 36, 31.6))
    ITDAL = P([(6.6, 46.6), (13.8, 46.7), (17.5, 44.8), (19.5, 42), (18.6, 40.3), (16, 37.8), (15.8, 36.3), (12.1, 36.9), (8, 38.6), (8, 41.6), (7.5, 43.7)])
    E['roma'] = [(-509, H('bc500', '^Rome$')), (-400, H('bc400', 'Roman Republic')), (-323, H('bc323', '^Rome$')),
                 (-300, H('bc300', 'Roman Republic')), (-264, U(H('bc300', 'Roman Republic'), ITALY_PEN)),
                 (-201, H('bc200', '^Rome$')), (-100, H('bc100', 'Roman Republic')),
                 (-44, D(RE1, B(24, 22, 35.5, 31.6))), (-30, RE1), (14, RE1), (100, R100), (106, U(R100, DACIA)),
                 (116, U(R100, DACIA, MESOP)), (118, U(R100, DACIA)), (200, U(R200, DACIA)), (258, U(R200, DACIA)),
                 (271, D(U(R200, DACIA), GAUL, PALM)), (274, R300), (300, R300), (394, R300), (395, W400),
                 (410, D(W400, BRIT)), (439, D(W400, BRIT, B(-10, 25, 12, 37.8), B(-10, 35.8, 3.3, 43.9))),
                 (476, I(W400, ITDAL))]

    # --- Han
    WU = Q([(108.5, 32), (122, 32.5), (124, 28), (118, 20), (104, 17), (104, 25), (108, 26)])
    SHU = Q([(97, 34.5), (107, 34), (110, 31), (108, 26), (104, 25), (104, 21), (97, 21)])
    HD = H('200', '^Han$')
    E['han'] = [(-206, H('bc200', 'Han Empire')), (-141, H('bc200', 'Han Empire')), (-100, H('bc100', 'Han Empire')),
                (-60, H('bc1', '^Han$')), (25, H('bc1', '^Han$')), (100, H('100', '^Han$')), (184, HD), (190, HD),
                (215, D(HD, WU, SHU)), (220, D(HD, WU, SHU))]

    # --- Byzantine
    AFR = P([(0, 35), (0, 36.5), (10, 37.6), (11.6, 37.2), (20, 32.2), (21, 30.5), (10, 30.5), (7, 33.5), (3, 34.5)])
    SPSE = P([(-6.5, 36), (-5.4, 36.9), (-1.6, 38.2), (-0.6, 38.8), (0.3, 38.7), (-0.8, 37.3), (-2.2, 36.6), (-5.6, 35.9)])
    E5 = H('500', '^Eastern Roman')
    E6 = H('600', '^Eastern Roman')
    LEV = B(33.8, 29, 42, 37.2)
    NIC = Q([(26, 41.3), (31.5, 41.3), (32.5, 39), (29, 36.5), (26, 37.5)])
    B14 = H('1400', 'Byzantine')
    RUM = Q([(30.8, 39.8), (33, 41.0), (36, 41.0), (42, 41.3), (45, 41), (45, 36.5), (36.5, 36.6), (34, 37.0), (31.5, 37.2), (30.6, 38.5)])
    RUM_BIG = Q([(29.4, 40.3), (33, 41.6), (42, 41.6), (45, 41), (45, 36.5), (36.5, 36.0), (31.5, 36.2), (28.6, 37.5), (28.8, 39.5)])
    CONST = U(I(B14, B(27, 40.6, 30, 42)), P([(28.2, 41.0), (29.1, 41.3), (29.0, 40.95), (28.2, 40.9)]))
    E['bizantino'] = [(395, H('400', '^Eastern Roman')), (500, E5), (534, U(E5, AFR)), (554, U(E5, AFR, ITALY_ALL, SPSE)),
                      (565, U(E5, AFR, ITALY_ALL, SPSE)), (600, E6), (634, E6), (637, D(E6, LEV)),
                      (642, D(E6, LEV, B(24, 20, 34.2, 31.7))), (700, H('700', '^Eastern Roman')),
                      (800, H('800', 'Byzantine')), (900, H('900', 'Byzantine')), (1000, H('1000', 'Byzantine')),
                      (1025, H('1000', 'Byzantine')), (1071, H('1000', 'Byzantine')), (1081, D(H('1100', 'Byzantine'), RUM_BIG)),
                      (1100, D(H('1100', 'Byzantine'), RUM)), (1180, D(H('1200', 'Byzantine'), RUM)), (1200, D(H('1200', 'Byzantine'), RUM)), (1204, I(H('1200', 'Byzantine'), NIC)),
                      (1261, H('1279', 'Byzantine')), (1300, H('1300', 'Byzantine')), (1400, B14), (1452, CONST), (1453, CONST)]

    # --- Umayyad / Abbasid
    AB8 = H('800', '^Abbasid Caliphate$')
    COR, IDR, AGH = H('800', 'Emirate of C'), H('800', 'Idrisid'), H('800', 'Aghlabid')
    U750 = U(AB8, COR, IDR, AGH)
    TRANSOX = Q([(59, 41), (62, 38.8), (67, 37.2), (75, 37), (75, 46), (59, 46)])
    SIND = B(65.8, 22, 80, 32)
    IBER = B(-10, 35.95, 4, 44.5)
    E['omeya'] = [(661, D(U750, IBER, B(-18, 20, 11.5, 38), TRANSOX, SIND)),
                  (670, D(U750, IBER, B(-18, 20, 9.5, 38), TRANSOX, SIND)),
                  (698, D(U750, IBER, B(-18, 20, -1, 38), TRANSOX, SIND)),
                  (705, D(U750, IBER, TRANSOX, SIND)),
                  (712, D(U750, B(-10, 41.5, 4, 44.5), B(67, 37, 76, 46))),
                  (720, U750), (750, U750)]
    AB9 = H('900', 'Abbasid')
    E['abasi'] = [(750, D(U750, IBER)), (756, D(U750, IBER)), (788, D(U750, IBER, IDR)), (800, AB8), (809, AB8),
                  (900, AB9), (936, AB9), (945, I(AB9, IRAQ)), (1258, I(AB9, IRAQ))]

    # --- Tang
    S7, T8 = H('700', 'Sui Empire'), H('800', 'Tang Empire')
    TARIM = P([(74, 40.5), (76, 42.5), (80, 43), (88, 44.3), (95, 43.5), (96, 40), (92, 38.5), (80, 36.2), (75, 37.2)])
    CORE9 = Q([(104, 38), (116, 40), (120, 36), (117, 31), (108, 31), (104, 33)])
    E['tang'] = [(618, S7), (630, S7), (648, U(S7, TARIM)), (751, U(S7, TARIM)), (755, U(S7, TARIM)), (763, T8),
                 (800, T8), (875, T8), (907, T8)]

    # --- Mongol
    M12 = H('1200', 'Mongol Empire')
    M79 = H('1279', 'Mongol Empire', 'SUBJECTO')
    M13 = H('1300', 'Great Khanate|Chagatai|Golden Horde|Ilkhanate')
    SONG = Q([(99, 26), (103, 32.8), (110, 33.8), (121, 34.3), (123, 30), (122, 25), (115, 20.5), (108, 20.5), (104, 22.5), (99, 22)])
    YUN = Q([(97.5, 22), (97.5, 28.5), (104, 28.5), (106, 24), (104, 22)])
    G1215 = U(M12, I(M79, Q([(95, 37), (105, 36), (114, 35), (120, 38), (124, 40.5), (130, 45), (122, 50), (95, 50)])))
    G1221 = U(G1215, I(M79, Q([(50, 36), (62, 34), (70, 35.5), (75, 37), (80, 43), (95, 44), (95, 50), (70, 52), (55, 45)])))
    E['mongol'] = [(1206, M12), (1215, G1215), (1221, G1221), (1227, G1221),
                   (1234, D(M79, SONG, YUN, B(20, 25, 50, 45), B(20, 45, 60, 72))),
                   (1241, D(M79, SONG, YUN, B(25, 25, 50, 42))), (1259, D(M79, SONG)), (1279, M79), (1294, M79),
                   (1300, M13), (1335, H('1300', 'Great Khanate|Chagatai|Golden Horde')),
                   (1368, H('1300', 'Great Khanate|Chagatai|Golden Horde'))]

    # --- Ottoman
    def OT(y):
        return H(str(y), '^Ottoman Empire$', 'SUBJECTO')
    BITH = P([(29.2, 40.9), (30.6, 41.1), (31.2, 40.2), (30.4, 39.5), (29.3, 39.7)])
    NWANA = P([(26.2, 40.1), (26.5, 40.6), (29, 41.2), (31.6, 41.3), (32.2, 40.2), (31, 39.2), (28.5, 39.3), (26.5, 39.4)])
    THR = P([(26, 40.5), (26.2, 42), (28, 42.6), (29.1, 41.2), (28, 40.9), (26.8, 40.4)])
    O14 = OT(1400)
    E['otomano'] = [(1299, BITH), (1326, NWANA), (1362, U(NWANA, THR)), (1389, I(O14, B(19, 36, 34, 44.5))), (1400, O14),
                    (1402, I(O14, B(19, 36, 30.5, 46))), (1413, O14), (1492, OT(1492)), (1512, OT(1500)),
                    (1517, U(OT(1500), I(OT(1530), B(28, 12, 45, 37.5)))), (1530, OT(1530)), (1600, OT(1600)),
                    (1683, OT(1650)), (1699, OT(1700)), (1715, OT(1700)), (1768, OT(1700)), (1783, U(OT(1783), I(OT(1700), B(9, 12, 50, 37)))),
                    (1800, U(OT(1800), I(OT(1700), B(9, 12, 50, 37)))),
                    (1815, U(OT(1815), H('1815', '^Egypt$'), I(OT(1700), B(34, 12, 50, 37.2)))), (1878, OT(1878)), (1900, OT(1900)), (1914, H('1914', '^Ottoman Empire$')),
                    (1918, D(H('1914', '^Ottoman Empire$'), B(34, 10, 60, 36.9))),
                    (1920, H('1920', 'Ottoman Sultanate')), (1922, H('1920', 'Ottoman Sultanate'))]

    # --- Inca
    CUZ = P([(-72.8, -12.9), (-71.3, -12.9), (-70.9, -14.2), (-72.4, -14.6), (-73.2, -13.8)])
    PACH = P([(-79.2, -7.2), (-76.8, -6.8), (-73.5, -11), (-69.2, -14.2), (-68.6, -16.5), (-69.8, -18), (-71.5, -17.6), (-76.4, -13.9), (-78.8, -9.5)])
    E['inca'] = [(1438, CUZ), (1463, PACH), (1493, H('1500', 'Inca Empire')), (1527, U(H('1500', 'Inca Empire'), H('1530', 'Inca Empire'))),
                 (1533, U(H('1500', 'Inca Empire'), H('1530', 'Inca Empire')))]

    # --- Spain
    CA = H('1492', '^Castille$|^Arag')
    HISP = N('Dominican Rep.', 'Haiti')
    S1530 = H('1530', '^(Spain|Viceroyalty of New Spain|Cuba \\(Spain\\)|Hispaniola \\(Spain\\))$', 'SUBJECTO')
    IT_ES = H('1650', '^(Naples|Sicily|Sardinia|Milan)$')
    PERU = H('1530', 'Inca Empire')
    PHIL = N('Philippines')
    NL_ALL = N('Netherlands', 'Belgium', 'Luxembourg')
    NL_S = N('Belgium', 'Luxembourg')
    SH = lambda y: H(str(y), 'Spanish Habsburg', 'SUBJECTO')
    SP = lambda y: H(str(y), '^Spain$', 'SUBJECTO')
    LUIS = H('1783', 'Luisiana')
    RIF = I(N('Morocco'), Q([(-6.3, 35.95), (-2, 35.3), (-1.8, 35.0), (-4, 34.75), (-6.4, 34.9)]))
    E['espanol'] = [(1492, CA), (1500, U(CA, HISP)), (1530, U(S1530, IT_ES)), (1545, U(S1530, IT_ES, PERU)),
                    (1556, U(S1530, IT_ES, PERU, NL_ALL)), (1571, U(S1530, IT_ES, PERU, NL_ALL, PHIL)),
                    (1600, U(SH(1650), NL_S, PHIL)), (1650, U(SH(1650), NL_S, PHIL)), (1700, U(SH(1700), NL_S, PHIL)),
                    (1714, U(SP(1715), PHIL)), (1762, U(SP(1715), PHIL)), (1763, U(SP(1783), LUIS, PHIL)), (1783, U(SP(1783), LUIS, PHIL)),
                    (1800, U(SP(1800), PHIL)), (1810, U(SP(1815), PHIL)),
                    (1825, N('Spain', 'Cuba', 'Puerto Rico', 'Philippines')),
                    (1885, N('Spain', 'Cuba', 'Puerto Rico', 'Philippines', 'Eq. Guinea', 'W. Sahara')),
                    (1898, N('Spain', 'Cuba', 'Puerto Rico', 'Philippines', 'Eq. Guinea', 'W. Sahara')),
                    (1899, N('Spain', 'Eq. Guinea', 'W. Sahara')), (1912, U(N('Spain', 'Eq. Guinea', 'W. Sahara'), RIF)),
                    (1956, N('Spain', 'Eq. Guinea', 'W. Sahara')), (1968, N('Spain', 'W. Sahara')),
                    (1976, N('Spain', 'W. Sahara'))]

    # --- Mughal
    HIND = P([(69.5, 34.5), (74.5, 34.5), (77.5, 32), (80.5, 28.5), (82, 25.5), (77, 24.5), (73, 26.5), (70, 29)])
    KABUL = P([(67, 35.8), (71.3, 35.6), (71.5, 33.4), (68.5, 33), (67, 34)])
    DELHI = P([(76.3, 29.5), (78.5, 29.3), (78.6, 27.3), (76.6, 27.3)])
    MU = lambda y: H(str(y), 'Mughal')
    E['mogol'] = [(1526, U(HIND, KABUL)), (1530, MU(1530)), (1539, MU(1530)), (1545, KABUL), (1556, U(KABUL, HIND)),
                  (1600, D(MU(1650), B(70, 5, 90, 19.0))), (1650, MU(1650)), (1690, MU(1700)), (1707, MU(1700)), (1715, MU(1715)),
                  (1739, I(MU(1715), Q([(68, 34), (78, 32.5), (84, 26), (84, 22), (76, 21), (70, 24)]))),
                  (1760, P([(74, 31.5), (78.5, 31), (80.5, 27.5), (80, 25.5), (76, 25.5), (74, 28)])),
                  (1803, DELHI), (1857, DELHI)]

    # --- Russia
    RT = lambda y: H(str(y), 'Tsardom of Muscovy', 'SUBJECTO')
    RE = lambda y: H(str(y), '^Russian Empire$', 'SUBJECTO')
    VOLGA = P([(44, 56.5), (52, 56.5), (53, 52), (50, 46), (48, 45.5), (45.5, 46.5), (46, 50), (44, 53)])
    ALASKA = I(RE(1815), B(-180, 50, -125, 75))
    E['ruso'] = [(1547, RT(1530)), (1556, U(RT(1530), VOLGA)), (1600, RT(1600)), (1650, RT(1650)), (1700, RT(1700)),
                 (1721, RT(1715)), (1783, RE(1783)), (1800, RE(1800)), (1815, RE(1815)),
                 (1866, U(RE(1878), ALASKA)), (1867, RE(1878)), (1900, RE(1900)),
                 (1914, H('1914', '^Russia$', 'SUBJECTO')), (1917, H('1914', '^Russia$', 'SUBJECTO'))]

    # --- Qing
    MANCH = P([(119.5, 40.5), (124.5, 39.8), (129, 41.5), (131, 42.5), (134.5, 48), (130, 50), (124, 51), (119.5, 49), (117.5, 43)])
    Q50 = H('1650', 'Manchu Empire')
    E['qing'] = [(1636, MANCH), (1644, U(MANCH, P([(113.5, 42), (119.5, 40.5), (122, 39), (118, 37.5), (114, 36), (112.5, 38)]))), (1650, Q50),
                 (1683, U(H('1700', 'Manchu Empire'), H('1700', 'Post-Ming'))), (1715, H('1715', 'Manchu Empire')),
                 (1759, H('1783', 'Qing Empire')), (1790, H('1783', 'Qing Empire')), (1800, H('1800', 'Qing Empire')),
                 (1815, H('1815', 'Manchu Empire')), (1858, H('1815', 'Manchu Empire')), (1860, H('1878', 'Manchu Empire')),
                 (1894, H('1878', 'Manchu Empire')), (1900, H('1900', 'Manchu Empire')), (1912, H('1900', 'Manchu Empire'))]

    # --- British
    EI = H('1600', 'England and Ireland', 'SUBJECTO')
    VIRG = P([(-77.5, 36.5), (-75.8, 36.6), (-75.9, 38), (-77.3, 38.3)])
    NECOL = P([(-71.5, 41.3), (-69.9, 41.6), (-70.6, 43), (-71.8, 42.8)])
    UK15 = H('1715', '^United Kingdom$', 'SUBJECTO')
    EIC83 = H('1783', '^(Bengal|India|Madras)$')
    CAN83 = H('1783', "^(Quebec|Rupert's Land|Acadian Peninsula \\(UK\\))$")
    UK83 = D(H('1783', '^UK$', 'SUBJECTO'), N('Guyana'))
    FLOR = P([(-87.6, 31), (-81.5, 30.7), (-80, 27), (-80.3, 25.1), (-81.8, 25.2), (-82.8, 27.8), (-84.5, 30), (-87.6, 30.2)])
    CAPE = P([(17.8, -29), (22, -28.5), (26.5, -30), (28.5, -31.5), (27.5, -33.8), (18, -35), (17.5, -32)])
    NATAL = P([(29, -27.3), (32.9, -26.8), (32.5, -28.6), (30, -31.2), (28.8, -29.5)])
    ADEN = P([(43.3, 12.6), (45, 13.6), (52, 15.5), (53.1, 16.6), (52, 19), (48, 17), (44.5, 14), (43.4, 13.3)])
    LBURMA = P([(94.2, 16), (94.5, 19.8), (97.5, 19.5), (98.5, 16), (98.6, 10), (97.5, 13)])
    GOLD = I(N('Ghana'), B(-3.5, 4.5, 1.5, 6.8))
    L1850 = ['United Kingdom', 'Ireland', 'Canada', 'Australia', 'New Zealand', 'India', 'Pakistan', 'Bangladesh',
             'Sri Lanka', 'Guyana', 'Belize', 'Jamaica', 'Bahamas', 'Trinidad and Tobago', 'Malta', 'Hong Kong',
             'Singapore', 'Falkland Is.', 'Bermuda', 'Mauritius']
    L1880 = L1850 + ['Cyprus', 'South Africa', 'Lesotho', 'Sierra Leone', 'Gambia', 'Fiji', 'Malaysia']
    L1900 = [n for n in L1880] + ['Egypt', 'Sudan', 'S. Sudan', 'Nigeria', 'Ghana', 'Kenya', 'Uganda', 'Zambia', 'Zimbabwe',
                                  'Malawi', 'Botswana', 'eSwatini', 'Somaliland', 'Myanmar', 'Brunei', 'Papua New Guinea',
                                  'Solomon Is.', 'Kuwait', 'Bahrain', 'United Arab Emirates', 'Barbados']
    L1920 = L1900 + ['Tanzania', 'Iraq', 'Jordan', 'Israel', 'Palestine', 'Qatar', 'Namibia', 'Samoa', 'Nauru']
    rm = lambda lst, *xs: [n for n in lst if n not in xs]
    L1938 = rm(L1920, 'Ireland', 'Egypt', 'Iraq')
    L1948 = rm(L1938, 'India', 'Pakistan', 'Bangladesh', 'Myanmar', 'Sri Lanka', 'Israel', 'Palestine', 'Jordan')
    L1949 = rm(L1948, 'Canada', 'Australia', 'New Zealand', 'South Africa', 'Namibia', 'Samoa', 'Nauru', 'Papua New Guinea')
    L1957 = rm(L1949, 'Sudan', 'S. Sudan', 'Ghana', 'Malaysia')
    L1960 = rm(L1957, 'Nigeria', 'Somaliland', 'Cyprus', 'Singapore')
    L1962 = rm(L1960, 'Tanzania', 'Sierra Leone', 'Jamaica', 'Trinidad and Tobago', 'Uganda', 'Kuwait')
    L1966 = rm(L1962, 'Kenya', 'Zambia', 'Malawi', 'Malta', 'Gambia', 'Guyana', 'Botswana', 'Lesotho', 'Barbados')
    L1971 = rm(L1966, 'eSwatini', 'Mauritius', 'Bahrain', 'Qatar', 'United Arab Emirates', 'Fiji')
    L1980 = rm(L1971, 'Zimbabwe', 'Bahamas', 'Solomon Is.')
    L1984 = rm(L1980, 'Belize', 'Brunei')
    E['britanico'] = [(1600, EI), (1607, U(EI, VIRG)), (1650, U(EI, VIRG, NECOL, N('Barbados'))),
                      (1707, UK15), (1757, U(UK15, H('1783', '^Bengal$'))),
                      (1763, U(UK15, EIC83, CAN83, FLOR)), (1776, U(UK15, EIC83, CAN83, FLOR)),
                      (1783, U(UK83, CAN83, EIC83)),
                      (1815, U(N('United Kingdom', 'Ireland', 'Guyana', 'Sri Lanka', 'Jamaica', 'Malta', 'Trinidad and Tobago', 'Bahamas', 'Belize'),
                               CAN83, H('1815', 'British East India|New South Wales'), CAPE)),
                      (1850, U(N(*L1850), CAPE, NATAL)), (1880, U(N(*L1880), LBURMA, GOLD)),
                      (1900, U(N(*L1900), ADEN)), (1920, U(N(*L1920), ADEN)), (1938, U(N(*L1938), ADEN)),
                      (1946, U(N(*L1938), ADEN)), (1948, U(N(*L1948), ADEN)), (1949, U(N(*L1949), ADEN)),
                      (1957, U(N(*L1957), ADEN)), (1960, U(N(*L1960), ADEN)), (1962, U(N(*L1962), ADEN)),
                      (1966, U(N(*L1966), ADEN)), (1971, N(*L1971)), (1980, N(*L1980)), (1984, N(*L1984)),
                      (1997, N('United Kingdom', 'Hong Kong', 'Falkland Is.', 'Bermuda'))]

    # ================= new empires (2nd batch)
    def FORT(lon, lat, d=0.35):
        return P([(lon-d, lat-d), (lon+d, lat-d), (lon+d, lat+d), (lon-d, lat+d)])
    # --- Parthian
    PARTH0 = P([(54, 38.5), (58, 38.8), (61.5, 37), (60.5, 35), (56, 35.5), (54, 36.5)])
    E['parto'] = [(-247, PARTH0), (-200, H('bc200', '^Parthia$')), (-100, H('bc100', '^Parthia$')), (-1, H('bc1', 'Parthian Empire')),
                  (100, H('100', 'Parthian Empire')), (200, H('200', 'Parthian Empire')), (224, H('200', 'Parthian Empire'))]
    # --- Sasanian
    S2, S3, S4, S5 = H('200', 'Parthian Empire'), H('300', 'Parthian Empire'), H('400', '^Persia$'), H('500', 'Sasanian Empire')
    S6c = H('600', 'Sasanian Empire'); S6 = U(S6c, H('600', 'Sasanian dependencies'))
    KHOS = U(S6c, D(I(E6, B(24.5, 20, 42, 36.8)), B(23, 34.6, 28.8, 36.8)), I(E6, B(35, 36.8, 42, 41.5)))  # Khosrow II's occupation of Byzantine Syria, Egypt and eastern Anatolia
    E['sasanida'] = [(224, S2), (260, S3), (300, S3), (400, S4), (500, S5), (600, S6), (614, S6), (619, KHOS), (626, KHOS), (628, S6c), (636, S6c),
                     (637, D(S6c, B(38, 25, 48.3, 38))), (642, I(S6c, B(52, 22, 75, 42))), (651, I(S6c, B(56, 30, 66, 40)))]
    # --- Mali
    MA = lambda y: H(str(y), '^Mali$')
    E['mali'] = [(1235, MA(1200)), (1279, MA(1279)), (1300, MA(1300)), (1380, MA(1400)), (1400, MA(1400)), (1460, MA(1400)), (1492, MA(1492)),
                 (1500, MA(1500)), (1600, MA(1650)), (1670, MA(1700))]
    # --- Aztec
    VALLE = P([(-99.6, 19.95), (-98.7, 19.95), (-98.7, 19.05), (-99.6, 19.05)])
    AZ69 = P([(-100.2, 20.4), (-97.8, 20.6), (-96.5, 19.6), (-97, 18.2), (-98.6, 17.4), (-100, 18), (-100.4, 19.4)])
    AZE = H('1500', 'Aztec Empire')
    E['azteca'] = [(1428, VALLE), (1440, VALLE), (1469, AZ69), (1486, U(AZ69, H('1492', 'Mexihcah'))), (1502, AZE), (1519, AZE), (1521, AZE)]
    # --- Carolingian
    FK, CA8, CA9 = H('700', 'Frankish Kingdom', 'SUBJECTO'), H('800', 'Carolingian Empire'), U(H('900', 'West Francia'), H('900', 'East Francia'), H('900', 'Carolingian Empire'))
    E['carolingio'] = [(751, FK), (768, FK), (774, U(FK, I(CA8, B(7, 42, 14, 47)))), (800, CA8), (814, CA8), (843, CA9), (888, CA9)]
    # --- Gupta
    G3, G4, G5 = H('300', 'Gupta Empire'), H('400', 'Gupta Empire'), H('500', 'Gupta Empire')
    MAGADHA = Q([(82.5, 27.8), (88.6, 27.2), (88.6, 23.2), (82.5, 23.8)])
    E['gupta'] = [(320, G3), (335, G3), (375, G4), (415, G4), (467, G4), (500, G5), (530, G5), (550, I(G5, MAGADHA))]
    # --- Khmer
    KH = lambda y: H(str(y), 'Khmer Empire')
    E['jemer'] = [(802, I(KH(900), B(102, 10, 107.6, 15))), (900, KH(900)), (1000, KH(1000)), (1100, KH(1100)), (1181, KH(1100)), (1200, KH(1200)),
                  (1279, KH(1279)), (1300, KH(1300)), (1400, KH(1400)), (1431, I(KH(1400), B(102, 10, 107.6, 14.5)))]
    # --- Portuguese
    PT = N('Portugal')
    CEU, ELMINA, GOA = FORT(-5.32, 35.88, 0.25), FORT(-1.35, 5.1), FORT(73.95, 15.45, 0.3)
    MALACA, ORMUZ, MOZI, SOFALA = FORT(102.25, 2.2), FORT(56.4, 27.1, 0.35), FORT(40.7, -15.0, 0.4), FORT(34.8, -20.2, 0.4)
    BRC = P([(-35.0, -5.0), (-34.8, -8.0), (-37.0, -12.5), (-39.0, -17.5), (-40.8, -22.0), (-44.0, -23.2), (-48.6, -26.0), (-49.2, -25.0), (-45, -22.5), (-42.5, -20.0), (-40.5, -15.0), (-38.6, -11.0), (-36.2, -6.0)])
    BR17 = P([(-50, 0), (-44, -2), (-35, -5), (-39, -15), (-41, -22), (-48.6, -26.5), (-54, -28), (-55, -22), (-52, -15), (-55, -8), (-52, -3)])
    ANGC = P([(12.2, -6.0), (14.5, -6.5), (15.5, -9.5), (14.5, -12.5), (13.2, -13.0), (12.5, -12.0), (13.0, -9.0)])
    MOZC = P([(40.5, -10.5), (41, -12), (40.5, -16), (37, -18.5), (35.5, -22), (35.6, -24.5), (33, -26), (32.6, -25.5), (34.5, -21), (35.5, -17.5), (38.5, -15), (39.8, -11)])
    ISL = N('Cabo Verde', 'São Tomé and Principe')
    P1515 = U(PT, CEU, ELMINA, ISL, GOA, MALACA, ORMUZ, MOZI, SOFALA, BRC)
    P1700 = U(PT, ISL, N('Guinea-Bissau'), GOA, MOZC, ANGC, BR17, N('Macao'), N('Timor-Leste'))
    P1750 = U(PT, ISL, N('Guinea-Bissau'), GOA, MOZC, ANGC, N('Brazil'), N('Macao'), N('Timor-Leste'))
    P1822 = U(PT, ISL, N('Guinea-Bissau'), GOA, MOZC, ANGC, N('Macao'), N('Timor-Leste'))
    P1891 = U(PT, ISL, N('Guinea-Bissau', 'Angola', 'Mozambique', 'Macao', 'Timor-Leste'), GOA)
    E['portugues'] = [(1415, U(PT, CEU)), (1482, U(PT, CEU, ELMINA, N('Cabo Verde'))), (1500, U(PT, CEU, ELMINA, ISL)), (1515, P1515), (1557, U(P1515, N('Macao'))),
                      (1600, U(P1515, N('Macao'), ANGC)), (1700, P1700), (1750, P1750), (1820, P1750), (1822, P1822), (1885, P1822), (1891, P1891),
                      (1961, D(P1891, GOA)), (1974, D(P1891, GOA, N('Guinea-Bissau'))), (1975, D(P1891, GOA, N('Guinea-Bissau'))), (1976, N('Portugal', 'Macao')), (1999, N('Portugal', 'Macao'))]
    # --- French colonial empire
    FR = I(N('France'), B(-6, 41, 10, 52))
    FRG, ANTI, REU = I(N('France'), B(-55, 1, -51, 6.5)), I(N('France'), B(-62, 14, -60.5, 16.6)), I(N('France'), B(55, -21.5, 56, -20.8))
    QC0 = P([(-72.8, 46.0), (-70.6, 47.3), (-69.5, 47.9), (-69.8, 47.2), (-71.4, 46.5), (-72.6, 45.8)])
    NF63 = P([(-74.5, 45.3), (-71, 46.6), (-66, 49.2), (-64.2, 48.8), (-66.5, 48), (-70.5, 46.6), (-74.2, 45)])
    QUE83, SENG, PONDI = H('1783', '^Quebec$'), FORT(-16.4, 16.0, 0.4), FORT(79.8, 11.9, 0.25)
    ALG1, ALGN, ALGS = I(N('Algeria'), B(1.5, 36.2, 4, 37.2)), I(N('Algeria'), B(-2.5, 34, 8.7, 37.2)), I(N('Algeria'), B(-2.5, 30, 9, 37.2))
    COCH, SENC = I(N('Vietnam'), B(104, 8, 107.8, 11.6)), I(N('Senegal'), B(-17.6, 13.5, -14, 16.7))
    GABC, CONC = I(N('Gabon'), B(8.5, -2, 11, 1.5)), I(N('Congo'), B(11, -5, 16, -1))
    MOROC = D(N('Morocco'), RIF)
    OLD = U(FR, ANTI, FRG)
    L1900 = ['Algeria', 'Tunisia', 'Senegal', 'Mali', 'Guinea', "Côte d'Ivoire", 'Burkina Faso', 'Benin', 'Niger', 'Chad', 'Gabon', 'Congo', 'Central African Rep.',
             'Mauritania', 'Madagascar', 'Djibouti', 'Comoros', 'Vietnam', 'Laos', 'Cambodia', 'New Caledonia', 'Fr. Polynesia']
    L1920 = L1900 + ['Syria', 'Lebanon', 'Cameroon', 'Togo', 'Vanuatu']
    rm = lambda lst, *xs: [n for n in lst if n not in xs]
    L1946 = rm(L1920, 'Syria', 'Lebanon'); L1954 = rm(L1946, 'Vietnam', 'Laos', 'Cambodia'); L1956 = rm(L1954, 'Tunisia'); L1958 = rm(L1956, 'Guinea')
    L1960 = ['Algeria', 'Djibouti', 'Comoros', 'New Caledonia', 'Fr. Polynesia', 'Vanuatu']
    E['frances'] = [(1534, FR), (1608, U(FR, QC0)), (1663, U(FR, NF63, ANTI)), (1682, U(OLD, NF63, LUIS)), (1712, U(OLD, QUE83, LUIS, N('Haiti'), SENG)),
                    (1754, U(OLD, QUE83, LUIS, N('Haiti'), SENG, PONDI)), (1763, U(OLD, N('Haiti'), SENG, PONDI)), (1803, U(OLD, N('Haiti'), SENG, PONDI)),
                    (1804, U(OLD, SENG, PONDI)), (1830, U(OLD, REU, SENG, PONDI, ALG1)), (1848, U(OLD, REU, SENC, PONDI, ALGN)),
                    (1870, U(OLD, REU, SENC, ALGN, COCH, N('Cambodia', 'New Caledonia'))),
                    (1885, U(OLD, REU, ALGS, N('Senegal', 'Tunisia', 'Vietnam', 'Cambodia', 'New Caledonia', 'Fr. Polynesia'), GABC, CONC)),
                    (1900, U(OLD, REU, N(*L1900))), (1912, U(OLD, REU, N(*L1900), MOROC)), (1920, U(OLD, REU, N(*L1920), MOROC)), (1939, U(OLD, REU, N(*L1920), MOROC)),
                    (1946, U(OLD, REU, N(*L1946), MOROC)), (1954, U(OLD, REU, N(*L1954), MOROC)), (1956, U(OLD, REU, N(*L1956))), (1958, U(OLD, REU, N(*L1958))),
                    (1960, U(N('France'), N(*L1960))), (1962, U(N('France'), N(*rm(L1960, 'Algeria')))), (1975, U(N('France'), N('Djibouti', 'New Caledonia', 'Fr. Polynesia', 'Vanuatu'))),
                    (1977, U(N('France'), N('New Caledonia', 'Fr. Polynesia', 'Vanuatu'))), (1980, U(N('France'), N('New Caledonia', 'Fr. Polynesia')))]
    # --- fix: Albania, Macedonia and Thrace stayed Ottoman after 1878 (missing in that snapshot) -> take them from 1900
    E['otomano'] = [(y, U(g, I(OT(1900), B(18, 38.5, 30, 43.6))) if y == 1878 else g) for y, g in E['otomano']]
    return E


def area_k(g):
    return abs(geod.geometry_area_perimeter(g)[0]) / 1e9


def clean(g, tol):
    g = g.simplify(tol, preserve_topology=True)
    g = valid(g)
    polys = [g] if g.geom_type == 'Polygon' else list(getattr(g, 'geoms', []))
    out = []
    for p in polys:
        if p.geom_type != 'Polygon' or p.is_empty:
            continue
        if p.area < 0.02:
            continue
        holes = [h for h in p.interiors if Polygon(h).area > 0.5]
        out.append(orient(Polygon(p.exterior, holes), sign=-1.0))  # clockwise exterior for d3
    return out


def rnd(coords):
    return [[round(x, 2), round(y, 2)] for x, y in coords]


def to_geo(polys):
    mp = []
    for p in polys:
        rings = [rnd(p.exterior.coords)] + [rnd(h.coords) for h in p.interiors]
        mp.append(rings)
    return {'type': 'MultiPolygon', 'coordinates': mp}


if __name__ == '__main__':
    E = build()
    feats = []
    summary = {}
    for k, kfs in E.items():
        for y, g in kfs:
            if g is None or g.is_empty:
                raise SystemExit(f'empty {k} {y}')
            a = round(area_k(g))
            polys = [g] if g.geom_type == 'Polygon' else [p for p in g.geoms if p.geom_type == 'Polygon']
            polys = [orient(p, sign=-1.0) for p in polys if not p.is_empty]
            feats.append({'type': 'Feature', 'properties': {'e': k, 'y': y, 'a': a},
                          'geometry': mapping(MultiPolygon(polys))})
            summary.setdefault(k, []).append(f'{y}:{a}')
    for k, v in summary.items():
        print(k, ' '.join(v))
    json.dump({'type': 'FeatureCollection', 'features': feats}, open(W + 'keyframes.geojson', 'w'))
    print('features', len(feats))
