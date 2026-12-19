import collections
import collections.abc

if not hasattr(collections, "Mapping"):
    collections.Mapping = collections.abc.Mapping

from flask import Flask, render_template, request
from experta import DefFacts, Fact, KnowledgeEngine, MATCH, NOT, Rule

app = Flask(__name__)

NOMBRES_CULTIVO = {
    "cafe": "Café",
    "maiz": "Maíz",
    "frijol": "Frijol",
    "hortalizas": "Hortalizas",
    "arroz": "Arroz",
}

PREGUNTAS_POR_CULTIVO = {
    "cafe": {
        "cafe_roya_manchas": "¿Observas manchas anaranjadas o amarillentas polvosas en el envés de las hojas (posible roya)?",
        "cafe_broca_fruto": "¿Ves perforaciones pequeñas en frutos/cerezas o caída prematura de granos?",
        "cafe_cochinilla_raiz": "¿Notas cochinillas blancas, escamas en ramas/raíces o amarillamiento general con marchitez?",
        "cafe_sombra_exceso_sol": "¿Hay poca sombra o quemaduras por sol directo en hojas expuestas?",
        "cafe_suelo_drenaje": "¿El suelo permanece encharcado o con mal drenaje en zonas del cafetal?",
    },
    "maiz": {
        "maiz_cogollero": "¿Ves raspaduras en hojas tiernas, aserrín o gusanos dentro del cogollo?",
        "maiz_clorosis_nitrogeno": "¿Las hojas inferiores o la planta muestran amarillamiento o crecimiento lento?",
        "maiz_tizon_manchas": "¿Aparecen manchas alargadas, grises o marrones en las hojas (posible tizón o roya)?",
        "maiz_falta_humedad": "¿El suelo está seco o las hojas se enrollan/marchitan por falta de agua?",
        "maiz_malezas": "¿Hay malezas altas compitiendo fuerte en los surcos?",
    },
    "frijol": {
        "frijol_mosca_blanca_chupadores": "¿Observas mosca blanca, pulgones, tortuguillas/crisomélidos o hojas encrespadas/amarillas?",
        "frijol_mancha_antracnosis": "¿Ves manchas oscuras o angulares en hojas, tallos o vainas?",
        "frijol_pudricion_raiz": "¿Hay amarillamiento y marchitez con tallo/raíz dañada o exceso de humedad en el suelo?",
        "frijol_sequia_floracion": "¿Falta humedad en el suelo durante etapas sensibles como floración o llenado de vaina?",
        "frijol_malezas": "¿Hay malezas compitiendo con el frijol en las primeras semanas?",
    },
    "hortalizas": {
        "hort_plagas_chupadoras_minador": "¿Ves mosca blanca, áfidos, trips, ácaros o galerías/picaduras en las hojas?",
        "hort_tizon_mildiu_oidio": "¿Hay manchas húmedas/oscuras, polvillo blanco o manchas foliares en hojas o frutos?",
        "hort_marchitez_suelo": "¿Las plantas se marchitan pese a haber humedad o hay exceso de agua en el sustrato/suelo?",
        "hort_deficiencia_borde_flor": "¿Ves bordes secos en hojas o problemas en floración/cuajado de frutos?",
        "hort_estres_termico_riego": "¿Hay golpe de calor, riego irregular o malezas compitiendo en las camas?",
    },
    "arroz": {
        "arroz_piricularia_manchas": "¿Observas lesiones en forma de rombo/ojo con centro grisáceo o manchado en hojas/panoja?",
        "arroz_chinche_sogata_gusano": "¿Ves chinches, sogata, gusanos defoliadores o daño en tallos/granos?",
        "arroz_lamina_drenaje": "¿Hay problemas con la lámina de agua, desnivel del lote o encharcamiento mal manejado?",
        "arroz_clorosis_nutricion": "¿La planta muestra amarillamiento o bajo macollamiento por nutrición?",
        "arroz_malezas_arroz_rojo": "¿Hay malezas gramíneas, ciperáceas o plantas altas compitiendo en el lote?",
    },
}


class DiagnosticoCultivos(KnowledgeEngine):
    def __init__(self, cultivo="cafe", respuestas=None):
        super().__init__()
        self.cultivo = cultivo
        self.respuestas = respuestas or {}
        self.diagnostico = None

    @DefFacts()
    def _initial_action(self):
        yield Fact(action="diagnostico", cultivo=self.cultivo)

    @Rule(
        Fact(action="diagnostico", cultivo=MATCH.cultivo),
        NOT(Fact(respuesta_registrada=True)),
        salience=10,
    )
    def cargar_hechos(self, cultivo):
        self.declare(Fact(cultivo_actual=cultivo))
        for clave, valor in self.respuestas.items():
            self.declare(Fact(**{clave: bool(valor)}))
        self.declare(Fact(respuesta_registrada=True))

    # ================= CAFÉ =================
    @Rule(Fact(cultivo_actual="cafe"), Fact(cafe_roya_manchas=True))
    def cafe_regla_roya(self):
        self.diagnostico = {
            "cultivo": "Café",
            "titulo": "Alerta por posible Roya del Cafeto (Hemileia vastatrix)",
            "severidad": "Alta",
            "productos": (
                "Fungicidas protectores/sistémicos autorizados para roya del café (por ejemplo, oxicloruro/hidróxido de cobre "
                "o fungicidas triazoles/estrobirulinas según nivel de infección y etiqueta), acompañados de nutrición foliar "
                "balanceada (nitrógeno, magnesio, boro/zinc) para reducir defoliación."
            ),
            "acciones": (
                "1. Muestrea hojas del tercio medio e inferior para confirmar pústulas amarillas/anaranjadas en el envés. "
                "2. Regula exceso de sombra si hay humedad foliar constante y mantén nutrición equilibrada. "
                "3. Aplica el fungicida siguiendo dosis, intervalo y normativa local."
            ),
        }

    @Rule(Fact(cultivo_actual="cafe"), Fact(cafe_broca_fruto=True))
    def cafe_regla_broca(self):
        self.diagnostico = {
            "cultivo": "Café",
            "titulo": "Posible incidencia de Broca del café u otra plaga del fruto",
            "severidad": "Alta",
            "productos": (
                "Control biológico con hongo entomopatógeno Beauveria bassiana (en condiciones de humedad/sombra adecuadas), "
                "trampas artesanales con atrayentes alcohólicos y, si supera umbral técnico, insecticida autorizado para broca."
            ),
            "acciones": (
                "1. Realiza recolección sanitaria de frutos caídos y remanentes tras cosecha ('repela/pepita'). "
                "2. Instala o revisa trampas de monitoreo en bordes y lotes críticos. "
                "3. Aplica control biológico o químico dirigido cuando el grano esté susceptible."
            ),
        }

    @Rule(Fact(cultivo_actual="cafe"), Fact(cafe_cochinilla_raiz=True))
    def cafe_regla_cochinilla_raiz(self):
        self.diagnostico = {
            "cultivo": "Café",
            "titulo": "Posible cochinilla de la raíz / escamas o estrés radicular",
            "severidad": "Alta",
            "productos": (
                "Enmiendas orgánicas compostadas, bioestimulantes radiculares (ácidos húmicos/fúlvicos) y, "
                "según diagnóstico de campo, insecticida/control biológico autorizado para cochinilla o fungicida de suelo."
            ),
            "acciones": (
                "1. Desentierra con cuidado alrededor de plantas afectadas para revisar raíces y cuello. "
                "2. Mejora drenaje y aireación del suelo. "
                "3. Aplica tratamiento dirigido y repone nutrición gradualmente."
            ),
        }

    @Rule(Fact(cultivo_actual="cafe"), Fact(cafe_sombra_exceso_sol=True))
    def cafe_regla_sombra(self):
        self.diagnostico = {
            "cultivo": "Café",
            "titulo": "Desbalance de sombra o estrés por radiación solar directa",
            "severidad": "Media",
            "productos": (
                "Aminoácidos o extractos de algas antiestrés y fertilización foliar/edáfica equilibrada "
                "acorde a la carga productiva del cafetal."
            ),
            "acciones": (
                "1. Ajusta el manejo de árboles de sombra (siembra, poda o raleo según el caso). "
                "2. Protege plantas jóvenes o recién podadas del sol intenso. "
                "3. Evita sobrefertilizar si hay estrés hídrico o solar fuerte."
            ),
        }

    @Rule(Fact(cultivo_actual="cafe"), Fact(cafe_suelo_drenaje=True))
    def cafe_regla_drenaje(self):
        self.diagnostico = {
            "cultivo": "Café",
            "titulo": "Exceso de humedad o drenaje deficiente en el cafetal",
            "severidad": "Media-Alta",
            "productos": (
                "Materia orgánica bien compostada, acondicionador de suelo y bioestimulante radicular "
                "una vez evacuada el agua."
            ),
            "acciones": (
                "1. Abre canales o zanjas de desagüe para evitar acumulación de agua. "
                "2. Revisa raíces y cuello de la planta ante riesgo de pudrición. "
                "3. Monitorea amarillamiento o caída de hojas."
            ),
        }

    # ================= MAÍZ =================
    @Rule(Fact(cultivo_actual="maiz"), Fact(maiz_cogollero=True))
    def maiz_regla_cogollero(self):
        self.diagnostico = {
            "cultivo": "Maíz",
            "titulo": "Posible ataque de Gusano Cogollero (Spodoptera frugiperda)",
            "severidad": "Alta",
            "productos": (
                "Control biológico con Bacillus thuringiensis o nucleopoliedrovirus, cebos/aplicaciones focalizadas "
                "al cogollo o insecticida selectivo autorizado para cogollero en maíz."
            ),
            "acciones": (
                "1. Muestrea plantas en zigzag y observa el porcentaje de cogollos dañados o con larvas. "
                "2. Dirige la aplicación al interior del cogollo en etapas tempranas/intermedias. "
                "3. Rota modos de acción y evalúa a los pocos días."
            ),
        }

    @Rule(Fact(cultivo_actual="maiz"), Fact(maiz_clorosis_nitrogeno=True))
    def maiz_regla_nitrogeno(self):
        self.diagnostico = {
            "cultivo": "Maíz",
            "titulo": "Posible deficiencia de nitrógeno o nutrición en maíz",
            "severidad": "Media-Alta",
            "productos": (
                "Fertilizante nitrogenado (como urea o nitrato según disponibilidad y manejo) o fórmula NPK "
                "aplicada al suelo con humedad adecuada, y fertilizante foliar con nitrógeno/zinc si aplica."
            ),
            "acciones": (
                "1. Verifica si el amarillamiento inicia en hojas viejas o en V desde la nervadura central. "
                "2. Aplica fertilizante al suelo cerca de la hilera (sin quemar tallo) cuando haya humedad. "
                "3. Realiza el reabono oportuno antes de etapas críticas del cultivo."
            ),
        }

    @Rule(Fact(cultivo_actual="maiz"), Fact(maiz_tizon_manchas=True))
    def maiz_regla_tizon(self):
        self.diagnostico = {
            "cultivo": "Maíz",
            "titulo": "Posible tizón foliar o roya en maíz",
            "severidad": "Media-Alta",
            "productos": (
                "Fungicidas protectores o sistémicos autorizados para enfermedades foliares del maíz "
                "y micronutrientes foliares de apoyo."
            ),
            "acciones": (
                "1. Identifica si las manchas son alargadas (tizón) o pústulas (roya) en el follaje. "
                "2. Aplica fungicida según severidad y etapa del cultivo respetando etiqueta. "
                "3. Maneja residuos de cosecha en ciclos siguientes."
            ),
        }

    @Rule(Fact(cultivo_actual="maiz"), Fact(maiz_falta_humedad=True))
    def maiz_regla_sequia(self):
        self.diagnostico = {
            "cultivo": "Maíz",
            "titulo": "Déficit hídrico o estrés por sequía en maíz",
            "severidad": "Alta",
            "productos": (
                "Riego oportuno (especialmente clave cerca de floración y llenado de grano) y bioestimulantes "
                "con aminoácidos o extracto de algas."
            ),
            "acciones": (
                "1. Revisa humedad del suelo y prioriza riego si el cultivo entra en floración/llenado. "
                "2. Conserva cobertura o rastrojo cuando corresponda. "
                "3. Evita aplicaciones foliares pesadas en horas de máximo calor."
            ),
        }

    @Rule(Fact(cultivo_actual="maiz"), Fact(maiz_malezas=True))
    def maiz_regla_malezas(self):
        self.diagnostico = {
            "cultivo": "Maíz",
            "titulo": "Competencia por malezas en el maizal",
            "severidad": "Media",
            "productos": (
                "Deshierba mecánica/manual (aporque/limpia) o herbicida selectivo/dirigido autorizado para maíz "
                "según tipo de maleza, seguido de fertilización."
            ),
            "acciones": (
                "1. Elimina malezas temprano para evitar pérdida de rendimiento. "
                "2. Aprovecha el aporque para dar soporte al tallo y controlar malezas en el surco. "
                "3. Fertiliza tras dejar el lote limpio."
            ),
        }

    # ================= FRIJOL =================
    @Rule(Fact(cultivo_actual="frijol"), Fact(frijol_mosca_blanca_chupadores=True))
    def frijol_regla_chupadores(self):
        self.diagnostico = {
            "cultivo": "Frijol",
            "titulo": "Presencia de mosca blanca o insectos plaga en frijol",
            "severidad": "Alta",
            "productos": (
                "Jabón potásico, aceites agrícolas o insecticidas selectivos/sistémicos autorizados para frijol "
                "según la plaga presente (mosca blanca, pulgones, crisomélidos)."
            ),
            "acciones": (
                "1. Revisa el envés de las hojas y controla temprano, ya que vectores como mosca blanca pueden transmitir virus. "
                "2. Aplica en horas frescas con buena cobertura. "
                "3. Monitorea y rota ingredientes activos según etiqueta."
            ),
        }

    @Rule(Fact(cultivo_actual="frijol"), Fact(frijol_mancha_antracnosis=True))
    def frijol_regla_enfermedad(self):
        self.diagnostico = {
            "cultivo": "Frijol",
            "titulo": "Posible antracnosis, mancha angular o enfermedad foliar en frijol",
            "severidad": "Alta",
            "productos": (
                "Fungicidas cúpricos o fungicidas protectores/sistémicos autorizados para frijol "
                "y fertilizante foliar equilibrado."
            ),
            "acciones": (
                "1. Observa lesiones en hojas, pecíolos o vainas (clave en calidad de semilla/grano). "
                "2. Evita trabajar o regar cuando el follaje esté mojado en exceso. "
                "3. Aplica el fungicida respetando dosis y período de carencia."
            ),
        }

    @Rule(Fact(cultivo_actual="frijol"), Fact(frijol_pudricion_raiz=True))
    def frijol_regla_raiz(self):
        self.diagnostico = {
            "cultivo": "Frijol",
            "titulo": "Posible pudrición radicular o exceso de humedad en frijol",
            "severidad": "Alta",
            "productos": (
                "Mejora de drenaje, bioestimulantes radiculares y fungicida protector de suelo autorizado "
                "para frijol si hay presión de hongos radiculares."
            ),
            "acciones": (
                "1. Evacúa agua estancada y evita suelos mal drenados o compactados. "
                "2. Revisa raíces y cuello del tallo en plantas marchitas o amarillas. "
                "3. Mantén ventilación y buen manejo de humedad."
            ),
        }

    @Rule(Fact(cultivo_actual="frijol"), Fact(frijol_sequia_floracion=True))
    def frijol_regla_sequia(self):
        self.diagnostico = {
            "cultivo": "Frijol",
            "titulo": "Estrés por falta de agua en etapa sensible del frijol",
            "severidad": "Alta",
            "productos": (
                "Riego moderado y oportuno, junto con bioestimulantes (aminoácidos o extractos de algas) "
                "para apoyar floración y llenado de vaina."
            ),
            "acciones": (
                "1. Asegura humedad suficiente durante floración y formación/llenado de vainas. "
                "2. Evita encharcar al regar. "
                "3. Monitorea aborto de flores o vainas."
            ),
        }

    @Rule(Fact(cultivo_actual="frijol"), Fact(frijol_malezas=True))
    def frijol_regla_malezas(self):
        self.diagnostico = {
            "cultivo": "Frijol",
            "titulo": "Competencia por malezas en cultivo de frijol",
            "severidad": "Media",
            "productos": (
                "Limpia manual/mecánica oportuna o herbicida autorizado para frijol según tipo de maleza."
            ),
            "acciones": (
                "1. Realiza la limpia temprano sin dañar raíces superficiales del frijol. "
                "2. Evita malezas que den sombra excesiva o alberguen plagas. "
                "3. Mantén el cultivo limpio en etapas iniciales."
            ),
        }

    # ================= HORTALIZAS =================
    @Rule(Fact(cultivo_actual="hortalizas"), Fact(hort_plagas_chupadoras_minador=True))
    def hort_regla_plagas(self):
        self.diagnostico = {
            "cultivo": "Hortalizas",
            "titulo": "Plagas en hortalizas (mosca blanca, pulgones, trips, ácaros o minador)",
            "severidad": "Alta",
            "productos": (
                "Jabón potásico, aceite agrícola/nim, acaricidas/insecticidas específicos autorizados para la hortaliza "
                "y trampas cromáticas para monitoreo."
            ),
            "acciones": (
                "1. Identifica la plaga exacta (en hortalizas los tiempos de cosecha son cortos, revisa días a cosecha/carencia). "
                "2. Aplica en horas frescas cubriendo bien el envés de las hojas. "
                "3. Rota modos de acción y mantén control de malezas hospederas."
            ),
        }

    @Rule(Fact(cultivo_actual="hortalizas"), Fact(hort_tizon_mildiu_oidio=True))
    def hort_regla_enfermedad(self):
        self.diagnostico = {
            "cultivo": "Hortalizas",
            "titulo": "Posible enfermedad foliar o de fruto en hortalizas (tizón, mildiu, oídio o mancha)",
            "severidad": "Alta",
            "productos": (
                "Fungicidas protectores o sistémicos autorizados para la hortaliza y patógeno (como cúpricos, azufre "
                "donde aplique o fungicidas específicos) y fertilizante foliar de recuperación."
            ),
            "acciones": (
                "1. Elimina hojas o frutos muy afectados y sácalos del lote. "
                "2. Mejora ventilación y evita mojar el follaje en exceso. "
                "3. Respeta estrictamente el intervalo de seguridad antes de cosechar."
            ),
        }

    @Rule(Fact(cultivo_actual="hortalizas"), Fact(hort_marchitez_suelo=True))
    def hort_regla_suelo(self):
        self.diagnostico = {
            "cultivo": "Hortalizas",
            "titulo": "Marchitez o problema radicular / de humedad en hortalizas",
            "severidad": "Alta",
            "productos": (
                "Ajuste de riego/drenaje, enmienda orgánica compostada, bioestimulantes radiculares y, "
                "si aplica, fungicida de suelo autorizado para el cultivo."
            ),
            "acciones": (
                "1. Revisa si hay exceso de agua, falta de humedad o marchitez en plantas aisladas. "
                "2. Evita encharcamiento en camas o surcos. "
                "3. Retira plantas severamente enfermas si sospechas patógenos de suelo."
            ),
        }

    @Rule(Fact(cultivo_actual="hortalizas"), Fact(hort_deficiencia_borde_flor=True))
    def hort_regla_nutricion(self):
        self.diagnostico = {
            "cultivo": "Hortalizas",
            "titulo": "Posible desbalance nutricional (calcio, potasio, boro o NPK) en hortalizas",
            "severidad": "Media",
            "productos": (
                "Fertilizante NPK balanceado según etapa, aporte de potasio y, donde corresponda, calcio/boro "
                "o fertilizante foliar completo para hortalizas."
            ),
            "acciones": (
                "1. Observa si el síntoma está en bordes de hoja, brotes o flores/frutos. "
                "2. Mantén humedad uniforme para facilitar la absorción de nutrientes (como el calcio). "
                "3. Fertiliza de forma fraccionada."
            ),
        }

    @Rule(Fact(cultivo_actual="hortalizas"), Fact(hort_estres_termico_riego=True))
    def hort_regla_estres(self):
        self.diagnostico = {
            "cultivo": "Hortalizas",
            "titulo": "Estrés por temperatura, riego irregular o malezas en hortalizas",
            "severidad": "Media",
            "productos": (
                "Bioestimulantes antiestrés (aminoácidos o extractos de algas) y acolchado/mulch para estabilizar "
                "humedad y temperatura."
            ),
            "acciones": (
                "1. Estabiliza la frecuencia de riego y evita cambios bruscos de humedad. "
                "2. Controla malezas y evalúa sombra temporal si hay calor extremo. "
                "3. Revisa la recuperación del cultivo en pocos días."
            ),
        }

    # ================= ARROZ =================
    @Rule(Fact(cultivo_actual="arroz"), Fact(arroz_piricularia_manchas=True))
    def arroz_regla_piricularia(self):
        self.diagnostico = {
            "cultivo": "Arroz",
            "titulo": "Posible piricularia (blast) o manchado en arroz",
            "severidad": "Alta",
            "productos": (
                "Fungicidas autorizados para piricularia/manchado en arroz y manejo nutricional equilibrado "
                "(evitando excesos de nitrógeno que favorecen la enfermedad)."
            ),
            "acciones": (
                "1. Revisa lesiones en hojas, cuello de panoja o grano. "
                "2. Evita sobredosis de nitrógeno y mantén buen manejo del agua. "
                "3. Aplica el fungicida recomendado según etapa y etiqueta."
            ),
        }

    @Rule(Fact(cultivo_actual="arroz"), Fact(arroz_chinche_sogata_gusano=True))
    def arroz_regla_plagas(self):
        self.diagnostico = {
            "cultivo": "Arroz",
            "titulo": "Presencia de plagas en arroz (chinches, sogata, gusanos o defoliadores)",
            "severidad": "Alta",
            "productos": (
                "Insecticidas o controles autorizados para arroz según la plaga presente y su etapa "
                "(vegetativa, macollamiento, floración o llenado de grano)."
            ),
            "acciones": (
                "1. Muestrea el lote para identificar la plaga principal y su nivel poblacional. "
                "2. Aplica respetando dosis, etiqueta y período de carencia. "
                "3. Evalúa el control tras la aplicación."
            ),
        }

    @Rule(Fact(cultivo_actual="arroz"), Fact(arroz_lamina_drenaje=True))
    def arroz_regla_agua(self):
        self.diagnostico = {
            "cultivo": "Arroz",
            "titulo": "Ajuste de lámina de agua, nivelación o drenaje en arroz",
            "severidad": "Media-Alta",
            "productos": (
                "Manejo hídrico (ajuste de nivel/drenaje) y bioestimulante o fertilización acorde "
                "a la etapa del arroz una vez corregido el nivel."
            ),
            "acciones": (
                "1. Revisa nivelación del lote y altura de la lámina de agua según etapa del cultivo. "
                "2. Corrige drenajes o entradas/salidas de agua si hay desbordes o zonas secas/saturadas. "
                "3. Monitorea macollamiento y vigor."
            ),
        }

    @Rule(Fact(cultivo_actual="arroz"), Fact(arroz_clorosis_nutricion=True))
    def arroz_regla_nutricion(self):
        self.diagnostico = {
            "cultivo": "Arroz",
            "titulo": "Posible deficiencia nutricional en arroz",
            "severidad": "Media",
            "productos": (
                "Fertilizante nitrogenado fraccionado (según etapa fenológica), fórmula balanceada y/o "
                "fertilización foliar con micronutrientes."
            ),
            "acciones": (
                "1. Verifica la etapa del arroz y la necesidad nutricional del lote. "
                "2. Aplica fertilización en el momento oportuno y con manejo de agua adecuado. "
                "3. Evita aplicaciones tardías excesivas."
            ),
        }

    @Rule(Fact(cultivo_actual="arroz"), Fact(arroz_malezas_arroz_rojo=True))
    def arroz_regla_malezas(self):
        self.diagnostico = {
            "cultivo": "Arroz",
            "titulo": "Presencia de malezas o arroz rojo compitiendo en el arrozal",
            "severidad": "Media-Alta",
            "productos": (
                "Herbicidas selectivos/postemergentes autorizados para arroz según maleza presente y, "
                "cuando aplique, manejo manual/mecánico o de semilla limpia."
            ),
            "acciones": (
                "1. Identifica malezas (gramíneas, ciperáceas, hoja ancha o arroz rojo) y su tamaño. "
                "2. Aplica control oportuno en etapas tempranas para proteger el rendimiento. "
                "3. Revisa compatibilidad con el manejo de agua y fertilización."
            ),
        }

    # ================= REGLA POR DEFECTO =================
    @Rule(Fact(cultivo_actual=MATCH.c), salience=-10)
    def regla_sin_sintomas_marcados(self, c):
        nombre = NOMBRES_CULTIVO.get(c, "Cultivo")
        self.diagnostico = {
            "cultivo": nombre,
            "titulo": f"Sin síntomas críticos reportados en {nombre}",
            "severidad": "Baja / Preventiva",
            "productos": (
                "No se requiere aplicación correctiva inmediata; opcionalmente manejo preventivo o "
                "fertilización de mantenimiento según etapa del cultivo."
            ),
            "acciones": (
                f"1. Mantén recorridos periódicos de observación en {nombre}. "
                "2. Conserva buen manejo de humedad, drenaje y control de malezas. "
                "3. Registra novedades para actuar a tiempo."
            ),
        }


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        cultivo = request.form.get("cultivo", "cafe")
        preguntas_cultivo = PREGUNTAS_POR_CULTIVO.get(cultivo, PREGUNTAS_POR_CULTIVO["cafe"])

        respuestas = {}
        sintomas_marcados = []
        for campo, texto_pregunta in preguntas_cultivo.items():
            marco_si = request.form.get(campo) == "si"
            respuestas[campo] = marco_si
            if marco_si:
                sintomas_marcados.append(texto_pregunta)

        engine = DiagnosticoCultivos(cultivo=cultivo, respuestas=respuestas)
        engine.reset()
        engine.run()

        return render_template(
            "resultado.html",
            diagnostico=engine.diagnostico,
            sintomas_marcados=sintomas_marcados,
        )

    return render_template("index.html", preguntas_por_cultivo=PREGUNTAS_POR_CULTIVO)


if __name__ == "__main__":
    app.run(debug=True)