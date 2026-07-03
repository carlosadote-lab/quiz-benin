"""
=========================================
   QUIZ BÉNIN PREMIUM 2026 - Version Kivy (design v2.0)
   À tester dans Pydroid 3, puis à compiler
   en .apk avec Buildozer (voir le README).

   Développé par Carlos ADOTE — Juin 2026
   Design conservé à l'identique de la version 2.0 :
   widgets Python purs (sans langage KV), palette
   sobre crème/blanc avec les couleurs du drapeau.
=========================================
"""

import json
import os
import random
import unicodedata

from kivy.app import App
from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.graphics import Color, Line, Rectangle, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen, ScreenManager, SlideTransition
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.utils import get_color_from_hex

# -------------------------------------------------
#  POLICE COMPATIBLE EMOJI (corrige les icônes invisibles sur APK Android)
# -------------------------------------------------
# Par défaut, la police intégrée à Kivy ('Roboto') ne contient AUCUN glyphe
# emoji (🌍, 🏆, ❤️...). Sur Pydroid, l'aperçu peut sembler correct, mais une
# fois compilé en APK, ces caractères n'apparaissent plus du tout.
# En ré-enregistrant un fichier de police sous le même nom interne 'Roboto',
# TOUTE l'application (Label, Button, TextInput) utilise automatiquement la
# nouvelle police, sans avoir à modifier le moindre autre widget.
# Placez un fichier "Symbola.ttf" (ou toute police couvrant à la fois le
# français et les emoji) dans le même dossier que ce fichier main.py.
_chemin_police_emoji = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Symbola.ttf")
if os.path.exists(_chemin_police_emoji):
    LabelBase.register(name="Roboto", fn_regular=_chemin_police_emoji)
# Si le fichier n'existe pas, on ne touche à rien : l'application continue
# avec la police par défaut de Kivy plutôt que de risquer un plantage.

# -------------------------------------------------
#  PALETTE (strictement identique à la version 2.0)
# -------------------------------------------------

FOND = get_color_from_hex("#F4F1EA")
CARTE = get_color_from_hex("#FFFFFF")
BORDURE = get_color_from_hex("#E4E0D4")
TEXTE = get_color_from_hex("#1C1C1E")
TEXTE_SECONDAIRE = get_color_from_hex("#6E6E73")

VERT = get_color_from_hex("#008751")
VERT_FONCE = get_color_from_hex("#00522F")
JAUNE = get_color_from_hex("#FCD116")
ROUGE = get_color_from_hex("#E8112D")
BLEU_LECTURE = get_color_from_hex("#1F3A5F")
GRIS_INFO = get_color_from_hex("#5A5A60")

TEINTE_CORRECT = get_color_from_hex("#E5F4EC")
TEINTE_FAUX = get_color_from_hex("#FBEAEC")

APP_VERSION = "4.0 Premium"
APP_AUTEUR = "Carlos ADOTE"
APP_DATE = "Juin 2026"

Window.clearcolor = FOND


def fonce(couleur, facteur=0.82):
    return (couleur[0] * facteur, couleur[1] * facteur, couleur[2] * facteur, couleur[3])


# -------------------------------------------------
#  WIDGETS RÉUTILISABLES
# -------------------------------------------------

class Carte(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            self._ombre_couleur = Color(0, 0, 0, 0.06)
            self._ombre = RoundedRectangle(radius=[18], pos=self.pos, size=self.size)
            self._fond_couleur = Color(*CARTE)
            self._fond = RoundedRectangle(radius=[18], pos=self.pos, size=self.size)
        with self.canvas.after:
            self._bord_couleur = Color(*BORDURE)
            self._bord = Line(width=1.1)
        self.bind(pos=self._maj, size=self._maj)
        self._maj()

    def _maj(self, *a):
        x, y = self.pos
        w, h = self.size
        self._ombre.pos = (x - 1, y - 5)
        self._ombre.size = (w, h)
        self._fond.pos = (x, y)
        self._fond.size = (w, h)
        self._bord.rounded_rectangle = (x, y, w, h, 18)

    def definir_teinte(self, rgba):
        self._fond_couleur.rgba = rgba


class BoutonArrondi(Button):
    def __init__(self, couleur=VERT, texte_couleur=(1, 1, 1, 1), **kwargs):
        super().__init__(**kwargs)
        self.background_color = (0, 0, 0, 0)
        self.background_normal = ""
        self.background_down = ""
        self.color = texte_couleur
        self.bold = True
        self._couleur_base = couleur
        with self.canvas.before:
            self._couleur = Color(*couleur)
            self._rect = RoundedRectangle(radius=[14], pos=self.pos, size=self.size)
        self.bind(pos=self._maj, size=self._maj, state=self._etat)

    def _maj(self, *a):
        self._rect.pos = self.pos
        self._rect.size = self.size

    def _etat(self, *a):
        self._couleur.rgba = fonce(self._couleur_base) if self.state == "down" else self._couleur_base

    def definir_couleur(self, couleur):
        self._couleur_base = couleur
        self._couleur.rgba = couleur


class BoutonContour(Button):
    """Bouton secondaire : fond blanc, bordure et texte colorés."""

    def __init__(self, couleur=VERT_FONCE, **kwargs):
        super().__init__(**kwargs)
        self.background_color = (0, 0, 0, 0)
        self.background_normal = ""
        self.background_down = ""
        self.color = couleur
        self.bold = True
        with self.canvas.before:
            self._fond_couleur = Color(*CARTE)
            self._fond = RoundedRectangle(radius=[14], pos=self.pos, size=self.size)
            self._bord_couleur = Color(*couleur)
            self._bord = Line(width=1.6)
        self.bind(pos=self._maj, size=self._maj)

    def _maj(self, *a):
        x, y = self.pos
        w, h = self.size
        self._fond.pos = (x, y)
        self._fond.size = (w, h)
        self._bord.rounded_rectangle = (x, y, w, h, 14)


class DrapeauBenin(Widget):
    """Dessine le drapeau du Bénin en vectoriel (aucune image externe requise)."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        with self.canvas:
            self._c_vert = Color(*VERT)
            self._r_vert = Rectangle()
            self._c_jaune = Color(*JAUNE)
            self._r_jaune = Rectangle()
            self._c_rouge = Color(*ROUGE)
            self._r_rouge = Rectangle()
            self._c_bord = Color(0, 0, 0, 0.18)
            self._bord = Line(width=1.1)
        self.bind(pos=self._dessiner, size=self._dessiner)
        self._dessiner()

    def _dessiner(self, *a):
        x, y = self.pos
        w, h = self.size
        largeur_verte = w * 0.4
        self._r_vert.pos = (x, y)
        self._r_vert.size = (largeur_verte, h)
        self._r_jaune.pos = (x + largeur_verte, y + h / 2)
        self._r_jaune.size = (w - largeur_verte, h / 2)
        self._r_rouge.pos = (x + largeur_verte, y)
        self._r_rouge.size = (w - largeur_verte, h / 2)
        self._bord.rectangle = (x, y, w, h)


class EnTete(BoxLayout):
    """Barre de marque en haut de chaque écran (vert + petit drapeau)."""

    def __init__(self, titre="", on_back=None, **kwargs):
        super().__init__(
            orientation="horizontal", size_hint=(1, None), height=dp(60),
            padding=[14, 8, 14, 8], spacing=8, **kwargs
        )
        with self.canvas.before:
            self._couleur = Color(*VERT_FONCE)
            self._rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._maj, size=self._maj)

        if on_back:
            retour = Button(
                text="< Retour", font_size="15sp", bold=True, size_hint=(None, 1), width=dp(84),
                background_color=(0, 0, 0, 0), background_normal="", color=(1, 1, 1, 1),
            )
            retour.bind(on_release=on_back)
            self.add_widget(retour)
        else:
            self.add_widget(Widget(size_hint=(None, 1), width=dp(84)))

        ancre = AnchorLayout(size_hint=(None, 1), width=dp(46))
        ancre.add_widget(DrapeauBenin(size_hint=(None, None), size=(dp(38), dp(26))))
        self.add_widget(ancre)

        self.titre_label = Label(text=titre, font_size="17sp", bold=True, color=(1, 1, 1, 1))
        self.titre_label.bind(width=lambda inst, val: setattr(inst, "text_size", (val, None)))
        self.titre_label.halign = "center"
        self.titre_label.valign = "middle"
        self.add_widget(self.titre_label)

        self.add_widget(Widget(size_hint=(None, 1), width=dp(84)))

    def _maj(self, *a):
        self._rect.pos = self.pos
        self._rect.size = self.size


class BarreProgression(Widget):
    """Barre de progression simple et sobre (XP, temps du mode chrono...)."""

    def __init__(self, couleur=VERT, fond=BORDURE, **kwargs):
        super().__init__(**kwargs)
        self.ratio = 0.0
        self._couleur_remplissage_base = couleur
        with self.canvas:
            self._c_fond = Color(*fond)
            self._r_fond = RoundedRectangle(radius=[8])
            self._c_remplissage = Color(*couleur)
            self._r_remplissage = RoundedRectangle(radius=[8])
        self.bind(pos=self._dessiner, size=self._dessiner)
        self._dessiner()

    def definir_ratio(self, ratio, couleur=None):
        self.ratio = max(0.0, min(1.0, ratio))
        if couleur:
            self._c_remplissage.rgba = couleur
        self._dessiner()

    def _dessiner(self, *a):
        x, y = self.pos
        w, h = self.size
        self._r_fond.pos = (x, y)
        self._r_fond.size = (w, h)
        largeur = w * self.ratio
        self._r_remplissage.pos = (x, y)
        self._r_remplissage.size = (max(largeur, 0), h)


def texte_repliable(label):
    """Permet à un Label de faire des retours à la ligne sur sa largeur."""
    label.bind(width=lambda inst, val: setattr(inst, "text_size", (val, None)))
    label.halign = "center"
    label.valign = "middle"


def paragraphe_repliable(texte, taille="15sp", couleur=TEXTE, gras=False, alignement="left"):
    """Label auto-dimensionné pour du texte long dans un ScrollView."""
    lbl = Label(
        text=texte, font_size=taille, color=couleur, bold=gras,
        size_hint_y=None, halign=alignement, valign="top",
    )
    lbl.bind(width=lambda inst, val: setattr(inst, "text_size", (val, None)))
    lbl.bind(texture_size=lambda inst, val: setattr(inst, "height", val[1]))
    return lbl


# -------------------------------------------------
#  CONTENU : QUESTIONS DU QUIZ (10 catégories, 310 questions)
# -------------------------------------------------

QUESTIONS = {
    "1": {
        "nom": "Géographie",
        "icone": "🌍",
        "color": "#2196F3",
        "questions": [
            {
                "q": "Quel fleuve fait office de frontière naturelle entre le Bénin et le Niger ?",
                "rep": [
                    "niger",
                    "le niger"
                ],
                "info": "1. Le fleuve Niger est le 3ème plus long d'Afrique.\n2. Il coule sur 4 200 km.\n3. Il délimite le Nord du Bénin.\n4. La zone est riche en biodiversité.\n5. C'est une voie de transport historique.\n6. Le pont de Malanville le traverse.\n7. Il irrigue les cultures de riz du Nord.\n8. Il subit des crues annuelles importantes.\n9. Le Parc W est situé à ses abords.\n10. Il est vital pour l'économie régionale."
            },
            {
                "q": "Quelle est la capitale politique officielle du Bénin ?",
                "rep": [
                    "porto-novo",
                    "porto novo"
                ],
                "info": "1. Porto-Novo est surnommée la ville aux trois noms.\n2. Hogbonou, Adjatchè et Porto-Novo.\n3. Elle est le siège de l'Assemblée Nationale.\n4. Située sur la lagune qui porte son nom.\n5. Célèbre pour son architecture afro-brésilienne.\n6. On y trouve le Musée de l'Ouémé.\n7. La ville a été fondée par les Goun.\n8. Elle est moins peuplée que Cotonou.\n9. Le jardin des plantes y est centenaire.\n10. Elle conserve son calme traditionnel."
            },
            {
                "q": "Quelle ville est considérée comme la capitale économique du Bénin ?",
                "rep": [
                    "cotonou"
                ],
                "info": "1. Cotonou signifie 'embouchure du fleuve de la mort' en fon.\n2. Elle abrite le plus grand port du pays.\n3. C'est le siège de fait du gouvernement.\n4. Le marché de Dantokpa y est le plus grand d'Afrique de l'Ouest.\n5. Elle est traversée par le chenal reliant la mer au lac Nokoué.\n6. C'est la ville la plus peuplée du Bénin.\n7. L'aéroport international Cardinal Bernardin Gantin y est situé.\n8. Le pont de Cotonou relie les deux rives du chenal."
            },
            {
                "q": "Quel lac abrite le célèbre village lacustre de Ganvié ?",
                "rep": [
                    "nokoue",
                    "nokoué",
                    "lac nokoue"
                ],
                "info": "1. Ganvié est surnommée la 'Venise de l'Afrique'.\n2. Le village a été fondé pour échapper aux razzias d'esclaves Fon.\n3. Les habitations sont construites sur pilotis.\n4. Les habitants se déplacent en pirogue.\n5. La pêche est l'activité économique principale.\n6. Le lac Nokoué communique avec la lagune de Porto-Novo.\n7. Des 'acadjas' (enclos à poissons) parsèment le lac.\n8. C'est une destination touristique majeure du pays."
            },
            {
                "q": "Quel massif montagneux se trouve dans le département de l'Atakora ?",
                "rep": [
                    "atakora",
                    "chaine de l'atakora",
                    "chaîne de l'atakora"
                ],
                "info": "1. La chaîne de l'Atakora traverse le Nord-Ouest du Bénin.\n2. Elle abrite le point culminant du pays, le mont Sokbaro.\n3. Le mont Sokbaro atteint environ 658 mètres.\n4. La région est habitée par les peuples Lamba et Berba.\n5. On y trouve les fameuses maisons-tours Tata Somba.\n6. Le climat y est plus frais que dans le Sud.\n7. Natitingou est surnommée la 'Suisse du Bénin'."
            },
            {
                "q": "Quel est le plus long fleuve entièrement béninois ?",
                "rep": [
                    "oueme",
                    "ouémé",
                    "fleuve oueme"
                ],
                "info": "1. L'Ouémé mesure environ 510 km.\n2. Il prend sa source dans les monts du Tchaourou.\n3. Il se jette dans le lac Nokoué.\n4. Il traverse le département qui porte son nom.\n5. Il est essentiel pour l'agriculture et la pêche.\n6. Des inondations saisonnières affectent sa vallée.\n7. Il alimente plusieurs barrages hydroagricoles."
            },
            {
                "q": "Quel parc national du Nord-Est du Bénin partage son nom avec un fleuve frontalier ?",
                "rep": [
                    "parc w",
                    "le parc w",
                    "w"
                ],
                "info": "1. Le Parc W doit son nom à la forme en W du fleuve Niger à cet endroit.\n2. Il est partagé entre le Bénin, le Niger et le Burkina Faso.\n3. Il fait partie d'une réserve de biosphère transfrontalière de l'UNESCO.\n4. On y trouve éléphants, lions et antilopes.\n5. Il est moins fréquenté que la Pendjari.\n6. C'est un site Ramsar de zones humides."
            },
            {
                "q": "Quel département abrite la ville de Parakou, surnommée la capitale du Nord ?",
                "rep": [
                    "borgou",
                    "le borgou"
                ],
                "info": "1. Parakou est le terminus du chemin de fer béninois.\n2. C'est un grand carrefour commercial vers le Niger et le Nigeria.\n3. Le Borgou est peuplé majoritairement par les Bariba.\n4. La fête traditionnelle de la Gaani y est célébrée.\n5. Parakou est la 3ème plus grande ville du Bénin.\n6. La région est productrice de coton et d'igname."
            },
            {
                "q": "Quel pays ne partage PAS de frontière avec le Bénin : Togo, Ghana, Nigeria ou Niger ?",
                "rep": [
                    "ghana",
                    "le ghana"
                ],
                "info": "1. Le Bénin est frontalier du Togo à l'Ouest.\n2. Il est frontalier du Nigeria à l'Est.\n3. Il est frontalier du Niger et du Burkina Faso au Nord.\n4. Le Ghana est plus loin à l'Ouest, séparé par le Togo.\n5. Le Bénin a une façade maritime de 121 km sur le golfe de Guinée.\n6. Sa superficie totale est d'environ 114 763 km²."
            },
            {
                "q": "Comment appelle-t-on la bande côtière sablonneuse et étroite du Sud du Bénin ?",
                "rep": [
                    "littoral",
                    "le littoral",
                    "cordon littoral"
                ],
                "info": "1. Le département du Littoral correspond à la ville de Cotonou.\n2. Le cordon littoral sépare l'océan des lagunes intérieures.\n3. Cette zone subit une forte érosion côtière.\n4. Des digues ont été construites pour protéger le rivage.\n5. C'est la zone la plus densément peuplée du pays.\n6. Le climat y est de type subéquatorial."
            },
            {
                "q": "Quelle rivière du Sud-Ouest du Bénin sert aussi de frontière avec le Togo ?",
                "rep": [
                    "mono",
                    "le mono",
                    "fleuve mono"
                ],
                "info": "1. Le fleuve Mono donne son nom à un département béninois.\n2. Il prend sa source au Togo.\n3. Il se jette dans l'océan Atlantique près de Grand-Popo.\n4. Sa vallée est propice à la riziculture.\n5. Le bas Mono forme une zone humide protégée.\n6. Grand-Popo, à son embouchure, est une station balnéaire réputée."
            },
            {
                "q": "Quelle ville du centre du Bénin est célèbre pour ses formations rocheuses et grottes sacrées ?",
                "rep": [
                    "dassa-zoume",
                    "dassa",
                    "dassa-zoumé"
                ],
                "info": "1. Dassa-Zoumè est entourée de 41 collines selon la tradition locale.\n2. Elle est surnommée la 'ville aux 41 collines'.\n3. Une grotte mariale y attire des pèlerins chrétiens chaque année.\n4. Elle se trouve dans le département des Collines.\n5. La région est aussi connue pour ses sites Vodoun.\n6. Le paysage contraste avec les plaines du Sud."
            },
            {
                "q": "Quel climat caractérise le Sud du Bénin, avec deux saisons des pluies ?",
                "rep": [
                    "subequatorial",
                    "subéquatorial",
                    "climat subequatorial"
                ],
                "info": "1. Le Sud connaît quatre saisons : deux pluvieuses, deux sèches.\n2. Le Nord, lui, a un climat tropical soudanien à une seule saison des pluies.\n3. La température moyenne annuelle dépasse souvent 26°C.\n4. L'harmattan, vent sec saharien, souffle en saison sèche.\n5. Les précipitations sont plus abondantes sur la côte."
            },
            {
                "q": "Quelle ville historique du Sud-Ouest fut un grand port de la traite négrière ?",
                "rep": [
                    "ouidah"
                ],
                "info": "1. Ouidah se trouve dans le département de l'Atlantique.\n2. Elle conserve la 'Route des Esclaves' classée par l'UNESCO.\n3. La Porte du Non-Retour symbolise ce passé douloureux.\n4. C'est aussi la capitale spirituelle du Vodoun.\n5. Le Musée d'Histoire de Ouidah occupe l'ancien fort portugais.\n6. Elle est située entre Cotonou et la frontière togolaise."
            },
            {
                "q": "Combien de départements compte le Bénin depuis le découpage administratif actuel ?",
                "rep": [
                    "12",
                    "douze"
                ],
                "info": "1. Le Bénin compte 12 départements depuis la réforme de 1999.\n2. Chaque département se subdivise en communes.\n3. Le pays compte 77 communes au total.\n4. Les départements les plus peuplés sont le Littoral et l'Atlantique.\n5. Cette décentralisation a renforcé la gouvernance locale."
            },
            {
                "q": "Quelle ville historique, ancienne capitale du royaume du Dahomey, se trouve dans le département du Zou ?",
                "rep": [
                    "abomey"
                ],
                "info": "1. Abomey est le chef-lieu du département du Zou.\n2. Elle conserve les palais royaux classés à l'UNESCO.\n3. Elle se situe à environ 140 km au nord de Cotonou.\n4. C'est un haut lieu de mémoire pour tout le Bénin.\n5. Elle reste un centre administratif et culturel important."
            },
            {
                "q": "Quel océan borde la côte Sud du Bénin ?",
                "rep": [
                    "atlantique",
                    "ocean atlantique",
                    "océan atlantique"
                ],
                "info": "1. Le Bénin est bordé par l'océan Atlantique, plus précisément le golfe de Guinée.\n2. Cette façade maritime mesure 121 km de long.\n3. Le port de Cotonou y est implanté.\n4. La côte est soumise à une érosion importante.\n5. Plusieurs stations balnéaires s'y trouvent, comme Grand-Popo."
            },
            {
                "q": "Quelle ville sert de chef-lieu au département de l'Atlantique ?",
                "rep": ['allada'],
                "info": "1. Allada est l'ancienne capitale du royaume du même nom, conquis par le Dahomey en 1724.\n2. Elle se situe à environ 50 km au nord de Cotonou.\n3. Le département de l'Atlantique entoure la ville de Cotonou sans l'inclure administrativement.\n4. Allada est réputée pour ses pépinières et la culture de l'ananas dans sa région.\n5. Elle reste un site historique important antérieur à la puissance du Dahomey."
            },
            {
                "q": 'Quelle ville est le chef-lieu du département du Mono, au Sud-Ouest du Bénin ?',
                "rep": ['lokossa'],
                "info": '1. Lokossa est située près de la frontière avec le Togo.\n2. Le département du Mono doit son nom au fleuve qui le traverse.\n3. La région est propice à la riziculture et à la pêche.\n4. Lokossa est un carrefour administratif et commercial du Sud-Ouest.\n5. Elle est proche de la ville balnéaire de Grand-Popo.'
            },
            {
                "q": "Quelle ville est le chef-lieu du département de l'Atacora, dans le Nord-Ouest du Bénin ?",
                "rep": ['natitingou'],
                "info": "1. Natitingou est surnommée la 'Suisse du Bénin' pour son relief vallonné.\n2. Elle est proche des célèbres maisons-tours Tata Somba.\n3. Le climat y est plus frais que dans le Sud du pays.\n4. C'est une porte d'entrée touristique vers le Parc de la Pendjari.\n5. Elle est habitée majoritairement par les Betammaribé et les Waaba."
            },
            {
                "q": "Quelle ville est le chef-lieu du département de l'Alibori, à l'extrême Nord du Bénin ?",
                "rep": ['kandi'],
                "info": "1. Kandi se situe non loin de la frontière avec le Niger.\n2. La région est connue pour ses traditions équestres.\n3. Le climat y est de type sahélien, plus sec que dans le Sud.\n4. L'élevage y occupe une place économique importante.\n5. Kandi est un carrefour commercial vers le Niger."
            },
            {
                "q": 'Quelle ville est le chef-lieu du département de la Donga, dans le Nord-Ouest du Bénin ?',
                "rep": ['djougou'],
                "info": "1. Djougou est l'une des plus grandes villes du Nord-Bénin.\n2. Elle est un carrefour commercial important vers le Togo.\n3. La population y est culturellement très diverse (Yoruba, Dendi, Lokpa...).\n4. La région produit notamment de l'igname et du coton.\n5. Djougou est reliée aux grands axes routiers nationaux."
            },
            {
                "q": 'Quelle ville est le chef-lieu du département des Collines, au centre du Bénin ?',
                "rep": ['dassa-zoume', 'dassa'],
                "info": "1. Dassa-Zoumè est entourée de collines sacrées selon la tradition locale.\n2. Elle accueille un important pèlerinage marial chaque année.\n3. La région abrite aussi des sites Vodoun et des grottes.\n4. Le département des Collines est une zone de transition climatique entre le Nord et le Sud.\n5. L'agriculture vivrière y est dominante."
            },
            {
                "q": "Quelle ville est le chef-lieu du département du Plateau, à l'Est du Bénin ?",
                "rep": ['sakete'],
                "info": "1. Sakété se situe près de la frontière avec le Nigeria.\n2. La région est habitée majoritairement par les Yoruba-Nagot.\n3. Le département du Plateau est réputé pour ses cultures vivrières.\n4. La ville entretient d'importants échanges commerciaux transfrontaliers.\n5. Elle se situe à l'Est du département de l'Ouémé."
            },
            {
                "q": 'Quelle ville est le chef-lieu du département du Couffo, au Sud-Ouest du Bénin ?',
                "rep": ['aplahoue'],
                "info": "1. Aplahoué se situe entre les départements du Mono et du Zou.\n2. Le Couffo est l'un des départements créés lors de la réforme administrative de 1999.\n3. La région tire son nom de la rivière Couffo qui la traverse.\n4. L'agriculture vivrière (maïs, manioc) y est très présente.\n5. C'est une zone densément peuplée du Sud-Ouest béninois."
            },
            {
                "q": "Quelle ville, déjà connue comme capitale politique du Bénin, est aussi le chef-lieu du département de l'Ouémé ?",
                "rep": ['porto-novo', 'porto novo'],
                "info": "1. Le département de l'Ouémé doit son nom au fleuve qui le borde.\n2. Porto-Novo concentre les grandes institutions politiques nationales.\n3. La région est aussi connue pour sa riche architecture afro-brésilienne.\n4. Le département est densément peuplé, notamment par les Goun et les Yoruba.\n5. Il est situé entre le lac Nokoué et la frontière nigériane."
            },
            {
                "q": "Quelle ancienne capitale royale, classée à l'UNESCO, est aussi le chef-lieu du département du Zou ?",
                "rep": ['abomey'],
                "info": "1. Abomey fut la capitale du royaume du Dahomey pendant plus de deux siècles.\n2. Le département du Zou est situé au centre-sud du Bénin.\n3. La région est marquée par une forte identité historique fon.\n4. L'agriculture (maïs, coton) y occupe une place importante.\n5. Bohicon, ville voisine, en est le principal centre commercial moderne."
            },
            {
                "q": 'Quelle métropole économique du Bénin est aussi le chef-lieu du département du Littoral, le plus petit du pays ?',
                "rep": ['cotonou'],
                "info": "1. Le Littoral est le seul département béninois entièrement urbain.\n2. Il correspond exactement aux limites administratives de la ville de Cotonou.\n3. C'est le département le plus densément peuplé du Bénin.\n4. Il concentre la majorité des activités portuaires et industrielles du pays.\n5. Son territoire est très réduit comparé aux onze autres départements."
            },
            {
                "q": "Sur environ combien de kilomètres le territoire du Bénin s'étend-il du Nord au Sud ?",
                "rep": ['700', '700 km', 'environ 700 km'],
                "info": '1. Cette longue forme étirée traverse plusieurs zones climatiques.\n2. Le Nord a un climat tropical sahélien, le Sud un climat subéquatorial.\n3. Cette diversité explique la variété des paysages et des cultures agricoles.\n4. La largeur du pays est beaucoup plus réduite que sa longueur.\n5. Cette configuration géographique influence fortement les transports intérieurs.'
            },
            {
                "q": "Quel est le nom du point culminant du Bénin, situé dans la chaîne de l'Atacora, à environ 658 mètres d'altitude ?",
                "rep": ['mont sokbaro', 'sokbaro'],
                "info": "1. Le mont Sokbaro se trouve dans le Nord-Ouest du pays.\n2. Il fait partie de la chaîne de montagnes de l'Atacora.\n3. Cette région est nettement plus fraîche et accidentée que le reste du Bénin.\n4. Elle attire les amateurs de randonnée et d'écotourisme.\n5. Le relief y favorise une biodiversité particulière."
            },
            {
                "q": 'Quelle ville frontalière avec le Niger est connue pour son important marché international et son pont sur le fleuve Niger ?',
                "rep": ['malanville'],
                "info": "1. Malanville se situe à l'extrême Nord du Bénin.\n2. Son marché international attire des commerçants de plusieurs pays voisins.\n3. Le pont reliant le Bénin au Niger y facilite les échanges commerciaux.\n4. La région est productrice de riz, notamment grâce aux aménagements du fleuve.\n5. C'est un point stratégique du commerce transsaharien régional."
            },
        ]
    },
    "2": {
        "nom": "Histoire",
        "icone": "📜",
        "color": "#795548",
        "questions": [
            {
                "q": "Comment appelait-on les guerrières du Dahomey ?",
                "rep": [
                    "amazones",
                    "agojie",
                    "agojié"
                ],
                "info": "1. Elles s'appelaient officiellement les Minon.\n2. Agojié est leur nom de combat.\n3. Créées sous le règne de Houegbadja.\n4. Elles étaient prêtes à mourir pour le Roi.\n5. Elles ont inspiré le film 'The Woman King'.\n6. Elles ne se mariaient pas durant leur service.\n7. Elles maniaient fusils et machettes.\n8. Redoutées par les légionnaires français.\n9. Symbole de la puissance féminine béninoise.\n10. Leur dernière survivante est morte en 1979."
            },
            {
                "q": "Quel roi est considéré comme le fondateur du Royaume du Dahomey au 17ème siècle ?",
                "rep": [
                    "houegbadja",
                    "houégbadja"
                ],
                "info": "1. Houegbadja a régné vers 1645-1685.\n2. Il a établi sa capitale à Abomey.\n3. Son nom signifie 'celui qui pose le tapis royal'.\n4. Il est le 3ème roi mais le vrai fondateur du royaume centralisé.\n5. Il a institué de nombreuses traditions royales fon.\n6. Chaque roi du Dahomey est associé à un animal symbolique.\n7. Son symbole était le poisson Agbo."
            },
            {
                "q": "Quel roi du Dahomey a conquis le royaume de Ouidah (Whydah) en 1727 ?",
                "rep": [
                    "agaja"
                ],
                "info": "1. Agaja a régné de 1718 à 1740.\n2. Il a conquis Allada en 1724 puis Ouidah en 1727.\n3. Ces conquêtes ont donné au Dahomey un accès direct à la mer.\n4. Cela a renforcé son contrôle sur le commerce, notamment la traite négrière.\n5. Il a dû faire face à la puissance rivale d'Oyo.\n6. Son symbole royal était le requin."
            },
            {
                "q": "Quel dernier roi indépendant du Dahomey a résisté à la conquête française ?",
                "rep": [
                    "behanzin",
                    "béhanzin"
                ],
                "info": "1. Béhanzin a régné de 1889 à 1894.\n2. Il a mené les guerres franco-dahoméennes de 1890 et 1892-1894.\n3. Son nom de règne signifiait 'l'œuf du monde'.\n4. Il a été vaincu malgré une résistance acharnée.\n5. Il fut exilé en Martinique puis en Algérie.\n6. Il est mort à Blida (Algérie) en 1906.\n7. Ses restes ont été rapatriés et inhumés à Abomey en 1928.\n8. Il est aujourd'hui une figure nationale de la résistance africaine."
            },
            {
                "q": "En quelle année le Dahomey a-t-il obtenu son indépendance de la France ?",
                "rep": [
                    "1960"
                ],
                "info": "1. L'indépendance a été proclamée le 1er août 1960.\n2. Hubert Maga en devient le premier président.\n3. Le pays s'appelait alors République du Dahomey.\n4. Cette année 1960 a vu 17 pays africains accéder à l'indépendance.\n5. Le 1er août reste la fête nationale du Bénin."
            },
            {
                "q": "En quelle année le Dahomey a-t-il changé de nom pour devenir le Bénin ?",
                "rep": [
                    "1975"
                ],
                "info": "1. Le changement a eu lieu le 30 novembre 1975.\n2. C'est le président Mathieu Kérékou qui l'a instauré.\n3. Le nom 'Bénin' fait référence à l'ancien golfe du Bénin.\n4. Le pays était alors en pleine période marxiste-léniniste.\n5. Le drapeau et les symboles nationaux ont aussi évolué."
            },
            {
                "q": "Quel événement historique de février 1990 a permis la transition pacifique vers la démocratie ?",
                "rep": [
                    "conference nationale",
                    "conférence nationale",
                    "la conference nationale"
                ],
                "info": "1. La Conférence Nationale des Forces Vives de la Nation s'est tenue à Cotonou.\n2. Elle a eu lieu du 19 au 28 février 1990.\n3. Elle a marqué la fin du régime marxiste-léniniste.\n4. Le Bénin est devenu un modèle de transition démocratique en Afrique.\n5. Nicéphore Soglo a été nommé Premier ministre de transition.\n6. Une nouvelle Constitution a été adoptée en décembre 1990."
            },
            {
                "q": "Quelle ville fut la capitale historique du royaume du Dahomey, aujourd'hui classée à l'UNESCO ?",
                "rep": [
                    "abomey"
                ],
                "info": "1. Les palais royaux d'Abomey sont classés au patrimoine mondial de l'UNESCO depuis 1985.\n2. Chaque roi y a fait construire son propre palais.\n3. Les bas-reliefs des palais racontent l'histoire du royaume.\n4. Un incendie en 1984 a endommagé une partie du site.\n5. Le musée historique d'Abomey occupe une partie des palais.\n6. Abomey se trouve dans le département du Zou."
            },
            {
                "q": "Quel roi du Dahomey, ayant régné au 19ème siècle, a développé le commerce de l'huile de palme ?",
                "rep": [
                    "ghezo",
                    "guezo"
                ],
                "info": "1. Ghézo a régné de 1818 à 1858.\n2. Il est arrivé au pouvoir après avoir renversé son frère Adandozan.\n3. Il a réorganisé l'armée et renforcé le corps des Amazones.\n4. Face à la pression britannique contre la traite, il a développé l'huile de palme.\n5. Son règne est souvent considéré comme un âge d'or du Dahomey.\n6. Il a résisté à plusieurs tentatives d'intervention européenne."
            },
            {
                "q": "Combien de rois a compté la dynastie du Dahomey, d'Houegbadja à Agoli-Agbo ?",
                "rep": [
                    "12",
                    "douze"
                ],
                "info": "1. On compte traditionnellement 12 rois du Dahomey.\n2. Le dernier, Agoli-Agbo, fut installé par les Français après Béhanzin.\n3. Chaque roi est représenté par un symbole et un proverbe (récade).\n4. Cette généalogie royale est encore célébrée à Abomey.\n5. Les danses traditionnelles racontent les exploits de chaque roi."
            },
            {
                "q": "Quel président béninois a dirigé le pays sous le régime marxiste-léniniste de 1972 à 1990 ?",
                "rep": [
                    "mathieu kerekou",
                    "kerekou",
                    "mathieu kérékou",
                    "kérékou"
                ],
                "info": "1. Mathieu Kérékou a pris le pouvoir par un coup d'État le 26 octobre 1972.\n2. Il a proclamé le marxisme-léninisme comme idéologie d'État en 1974.\n3. Il a accepté la transition démocratique en 1990.\n4. Il a été réélu démocratiquement président en 1996 et 2001.\n5. Il est surnommé le 'Caméléon' pour ses évolutions politiques.\n6. Il a quitté le pouvoir en 2006 après deux mandats démocratiques."
            },
            {
                "q": "Quel traité de 1894 a marqué la fin officielle de l'indépendance du royaume du Dahomey ?",
                "rep": [
                    "traite de 1894",
                    "traité de 1894",
                    "capitulation de 1894"
                ],
                "info": "1. Béhanzin se rend aux troupes françaises en janvier 1894.\n2. Le Dahomey devient alors une colonie française.\n3. Le territoire est intégré à l'Afrique Occidentale Française (AOF) en 1904.\n4. La colonisation dure jusqu'à l'indépendance de 1960.\n5. Cette période a profondément transformé l'administration locale."
            },
            {
                "q": "Quel ancien nom portait la région avant l'arrivée des royaumes Aja-Fon, peuplée par les Yoruba à l'Est ?",
                "rep": [
                    "pays nago",
                    "nago",
                    "royaume de ketou"
                ],
                "info": "1. Le royaume de Kétou, fondé par les Yoruba, est l'un des plus anciens de la région.\n2. Les Nagot (Yoruba du Bénin) ont une riche tradition orale et artistique.\n3. La ville de Kétou est toujours un centre culturel yoruba important.\n4. Ce royaume entretenait des liens étroits avec l'empire d'Oyo au Nigeria.\n5. Les masques Gelede y trouvent une partie de leurs racines."
            },
            {
                "q": "Qui a remplacé Béhanzin comme roi fantoche après la conquête française, marquant la fin de la monarchie souveraine ?",
                "rep": [
                    "agoli-agbo",
                    "agoli agbo"
                ],
                "info": "1. Agoli-Agbo a régné de 1894 à 1900 sous tutelle française.\n2. Il a été déposé et exilé par les autorités coloniales en 1900.\n3. Avec lui s'achève la monarchie traditionnelle du Dahomey.\n4. Le titre royal a été restauré symboliquement après l'indépendance.\n5. Aujourd'hui, les rois d'Abomey ont un rôle coutumier, sans pouvoir politique."
            },
            {
                "q": "Quel événement de 1977 a vu un groupe de mercenaires tenter un coup d'État contre Kérékou ?",
                "rep": [
                    "operation crevette",
                    "opération crevette",
                    "affaire des mercenaires"
                ],
                "info": "1. L'opération 'Crevette' a eu lieu le 16 janvier 1977.\n2. Des mercenaires européens ont attaqué l'aéroport de Cotonou.\n3. L'opération visait à renverser Mathieu Kérékou.\n4. Elle a échoué face à la résistance des forces béninoises.\n5. Cet épisode reste marquant dans la mémoire politique du pays."
            },
            {
                "q": "Quel roi du Dahomey, déposé en 1818, a été remplacé par son frère Ghézo ?",
                "rep": [
                    "adandozan"
                ],
                "info": "1. Adandozan a régné de 1797 à 1818.\n2. Il fut renversé par son frère Ghézo avec l'appui de marchands d'esclaves.\n3. Sa mémoire a longtemps été écartée des récits royaux officiels.\n4. Des historiens contemporains réévaluent aujourd'hui son règne.\n5. Son histoire illustre les rivalités de succession dans le royaume."
            },
            {
                "q": "Quel roi du Dahomey, fils d'Agaja, a régné de 1740 à 1774 et renforcé l'administration du royaume ?",
                "rep": ['tegbessou', 'tegbesu'],
                "info": "1. Tegbessou a consolidé les conquêtes de son père Agaja.\n2. Il a réorganisé l'administration royale et le commerce extérieur.\n3. Son règne marque un développement du commerce avec les Européens.\n4. Il fait partie des douze rois historiques d'Abomey.\n5. Sa récade (bâton royal symbolique) porte des symboles encore étudiés aujourd'hui."
            },
            {
                "q": "Quel roi du Dahomey a régné de 1774 à 1789, durant l'apogée du commerce avec les Européens sur la côte ?",
                "rep": ['kpengla'],
                "info": "1. Kpengla a succédé à Tegbessou sur le trône d'Abomey.\n2. Son règne se situe en pleine période de commerce transatlantique intense.\n3. Il a dû gérer les rivalités avec les royaumes côtiers voisins.\n4. Il fait partie de la dynastie continue des douze rois du Dahomey.\n5. Son successeur sera Agonglo."
            },
            {
                "q": 'Quel roi du Dahomey a régné de 1789 à 1797, juste avant le controversé Adandozan ?',
                "rep": ['agonglo'],
                "info": "1. Agonglo a tenté de maintenir l'équilibre du royaume face aux pressions extérieures.\n2. Son règne précède celui d'Adandozan, écarté plus tard de la mémoire officielle.\n3. Une de ses épouses, Agontimé, est associée par certains récits à la diaspora vaudou d'Haïti.\n4. Il fait partie des douze rois historiques d'Abomey.\n5. Son règne illustre les tensions de succession dans la monarchie dahoméenne."
            },
            {
                "q": "Quel roi du Dahomey a succédé à Ghézo en 1858 et régné jusqu'en 1889, juste avant Béhanzin ?",
                "rep": ['glele', 'glèlè'],
                "info": "1. Glèlè a poursuivi le développement du commerce de l'huile de palme initié par son père Ghézo.\n2. Son règne a vu se renforcer la pression coloniale française sur la côte.\n3. Il a maintenu le prestige militaire du royaume, notamment grâce aux Amazones.\n4. Son fils Béhanzin lui succède à sa mort en 1889.\n5. Il fait partie des douze rois historiques d'Abomey."
            },
            {
                "q": 'Quel royaume côtier, dont la capitale était Savi, fut conquis par le roi Agaja du Dahomey en 1727 ?',
                "rep": ['whydah', 'xweda', 'royaume de whydah', 'royaume de ouidah'],
                "info": "1. Ce royaume contrôlait un comptoir commercial stratégique sur la côte atlantique.\n2. Sa conquête a donné au Dahomey un accès direct à l'océan.\n3. La ville de Ouidah devient alors le principal port du royaume dahoméen.\n4. Plusieurs comptoirs européens (portugais, français, anglais) y étaient déjà installés.\n5. Cette conquête marque un tournant dans l'histoire commerciale du Dahomey."
            },
            {
                "q": 'Quelle congrégation catholique française a fondé sa première mission au Dahomey, à Ouidah, en 1861 ?',
                "rep": ['societe des missions africaines', 'sma', 'société des missions africaines'],
                "info": "1. Cette congrégation a fortement marqué l'implantation du christianisme dans le Golfe de Guinée.\n2. Elle a aussi développé des écoles et structures sanitaires locales.\n3. Le Bénin reste aujourd'hui l'un des pays les plus christianisés d'Afrique de l'Ouest.\n4. Cette mission a coexisté historiquement avec les pratiques religieuses traditionnelles Vodoun.\n5. Ouidah devient un centre religieux pluriel, chrétien et vodoun à la fois."
            },
            {
                "q": "Quel ancien comptoir fortifié portugais de Ouidah, devenu aujourd'hui un musée, témoigne de la présence européenne ancienne sur la côte ?",
                "rep": ['fort portugais', 'sao joao baptista de ajuda', 'fort de ouidah'],
                "info": "1. Ce fort, nommé São João Baptista de Ajudá, fut construit au XVIIIe siècle.\n2. Il abrite aujourd'hui le musée d'histoire de Ouidah.\n3. Il symbolise la présence portugaise sur la côte des esclaves.\n4. Le site retrace l'histoire de la traite négrière et du royaume du Dahomey.\n5. Il reste l'un des principaux sites mémoriels du pays."
            },
            {
                "q": "Jusqu'à quelle année l'enclave portugaise de Ouidah est-elle restée sous administration portugaise après l'indépendance du Dahomey ?",
                "rep": ['1961'],
                "info": "1. Cette petite enclave, héritage colonial portugais, a longtemps subsisté après 1960.\n2. Elle a finalement été annexée par les autorités dahoméennes en 1961.\n3. Cet épisode reste une curiosité historique de la décolonisation en Afrique de l'Ouest.\n4. Le site du fort est aujourd'hui intégré au patrimoine national béninois.\n5. Il illustre les lenteurs de la décolonisation portugaise comparée à la française."
            },
            {
                "q": "Quel général a renversé le président Hubert Maga lors du coup d'État militaire de 1963 ?",
                "rep": ['christophe soglo'],
                "info": "1. Ce coup d'État a ouvert une longue période d'instabilité politique au Dahomey.\n2. Christophe Soglo a ensuite dirigé un régime militaire de transition.\n3. Cette instabilité durera jusqu'à l'arrivée de Kérékou en 1972.\n4. Le pays a connu de nombreux changements de régime entre 1963 et 1972.\n5. Christophe Soglo est un parent éloigné de Nicéphore Soglo, futur président."
            },
            {
                "q": 'Quel organe collégial, réunissant à tour de rôle Maga, Apithy et Ahomadegbé, a gouverné le Dahomey de 1970 à 1972 ?',
                "rep": ['conseil presidentiel', 'conseil présidentiel'],
                "info": "1. Ce conseil visait à apaiser les rivalités régionales entre le Nord, le Sud-Est et le Centre.\n2. Chacun des trois dirigeants devait présider à tour de rôle.\n3. Cette solution de compromis n'a pas suffi à stabiliser durablement le pays.\n4. Elle prend fin avec le coup d'État de Mathieu Kérékou en octobre 1972.\n5. Elle illustre les tensions politiques régionales des débuts de l'indépendance."
            },
            {
                "q": "Quelle date précise marque l'arrivée au pouvoir de Mathieu Kérékou par un coup d'État militaire ?",
                "rep": ['26 octobre 1972', 'octobre 1972'],
                "info": "1. Ce coup d'État met fin à la période instable du Conseil Présidentiel.\n2. Kérékou dirigera le pays pendant près de 30 ans, avec des interruptions démocratiques.\n3. En 1975, il renomme le pays République Populaire du Bénin.\n4. Son régime adopte le marxisme-léninisme comme doctrine officielle en 1974.\n5. Il reviendra plus tard au pouvoir par la voie démocratique en 1996."
            },
            {
                "q": 'Quel nom portait le parti unique créé par Mathieu Kérékou en 1975 pour encadrer la vie politique du pays ?',
                "rep": ['parti de la revolution populaire du benin', 'prpb', 'parti de la révolution populaire du bénin'],
                "info": '1. Le PRPB était le seul parti politique autorisé durant la période marxiste-léniniste.\n2. Il encadrait étroitement la vie politique, économique et sociale du pays.\n3. Cette période dure de 1975 à 1990.\n4. La Conférence Nationale de 1990 met fin au système de parti unique.\n5. Le multipartisme est rétabli par la Constitution de décembre 1990.'
            },
            {
                "q": "Quel secteur s'est effondré à la fin des années 1980, plongeant le Bénin dans une grave crise qui a précipité la Conférence Nationale ?",
                "rep": ['secteur bancaire', 'banques', "les banques d'etat"],
                "info": "1. Plusieurs banques d'État se sont retrouvées en faillite à la fin des années 1980.\n2. Cette crise a entraîné des retards de salaires dans la fonction publique.\n3. Le mécontentement social grandissant a poussé Kérékou à accepter la Conférence Nationale.\n4. La crise illustre les limites du modèle économique marxiste-léniniste.\n5. Elle ouvre la voie à des réformes économiques libérales dans les années 1990."
            },
            {
                "q": 'Quel archevêque de Cotonou a présidé les travaux de la Conférence Nationale des Forces Vives en février 1990 ?',
                "rep": ['isidore de souza', 'monseigneur isidore de souza'],
                "info": "1. Sa présidence a été perçue comme un facteur clé de l'apaisement des débats.\n2. La Conférence Nationale s'est déroulée sans aucune effusion de sang.\n3. Elle a permis l'adoption d'une nouvelle Constitution démocratique fin 1990.\n4. Ce modèle de transition pacifique a inspiré d'autres pays africains.\n5. Monseigneur de Souza est resté une figure morale respectée du pays."
            },
            {
                "q": "Comment est souvent désigné, dans l'histoire politique africaine, le modèle de transition pacifique amorcé par le Bénin en 1990 ?",
                "rep": ['renouveau democratique', 'modele beninois', 'renouveau démocratique'],
                "info": "1. Ce 'renouveau démocratique' a marqué la fin du parti unique et le retour du multipartisme.\n2. Le Bénin est souvent cité comme pionnier de la démocratisation en Afrique francophone.\n3. Cette transition pacifique contraste avec des processus plus violents dans d'autres pays.\n4. Elle a permis l'alternance politique pacifique depuis plus de trois décennies.\n5. Ce modèle reste une référence en science politique africaine."
            },
        ]
    },
    "3": {
        "nom": "Personnalités",
        "icone": "👤",
        "color": "#9C27B0",
        "questions": [
            {
                "q": "Qui fut le premier président du Dahomey indépendant ?",
                "rep": [
                    "hubert maga"
                ],
                "info": "1. Hubert Maga est né à Parakou.\n2. Il a pris le pouvoir le 1er août 1960.\n3. Il était surnommé 'Le Père de l'Indépendance'.\n4. Il a fondé le parti PDU.\n5. Il a fait construire le palais de la présidence.\n6. Il a fait partie du Conseil Présidentiel.\n7. Il a étudié à l'école William Ponty.\n8. Il prônait l'unité nationale.\n9. Décédé en l'an 2000.\n10. Une statue lui rend hommage à Parakou."
            },
            {
                "q": "Quelle chanteuse béninoise, plusieurs fois lauréate de Grammy Awards, est mondialement célèbre ?",
                "rep": [
                    "angelique kidjo",
                    "angélique kidjo"
                ],
                "info": "1. Angélique Kidjo est née à Ouidah en 1960.\n2. Elle a remporté plusieurs Grammy Awards dans la catégorie musique du monde.\n3. Elle mélange afrobeat, jazz et musiques traditionnelles béninoises.\n4. Elle est ambassadrice de bonne volonté de l'UNICEF.\n5. Le magazine Time l'a citée parmi les 100 personnes les plus influentes.\n6. Elle a collaboré avec de nombreux artistes internationaux.\n7. Elle milite activement pour l'éducation des filles en Afrique."
            },
            {
                "q": "Quel président béninois a dirigé le pays de 2016 à 2026 et lancé de grandes réformes économiques ?",
                "rep": [
                    "patrice talon"
                ],
                "info": "1. Patrice Talon est un homme d'affaires devenu président en 2016.\n2. Il était surnommé le 'roi du coton' avant la politique.\n3. Il a porté le 'Programme d'Action du Gouvernement' (PAG).\n4. Il a engagé une réforme du système partisan béninois.\n5. Il a été réélu en 2021.\n6. Son mandat s'est achevé en 2026 avec la prise de fonction de Wadagni."
            },
            {
                "q": "Quel économiste et ancien ministre des Finances est devenu président du Bénin en 2026 ?",
                "rep": [
                    "romuald wadagni",
                    "wadagni"
                ],
                "info": "1. Romuald Wadagni a été ministre des Finances pendant les deux mandats de Talon.\n2. Il est reconnu pour ses succès en gestion macroéconomique.\n3. Il a été investi président le 24 mai 2026.\n4. Il a fait ses études supérieures en France.\n5. Il a supervisé plusieurs émissions obligataires internationales du Bénin.\n6. Il incarne la continuité des réformes économiques de son prédécesseur."
            },
            {
                "q": "Quel président béninois a été le premier élu démocratiquement après la Conférence Nationale de 1990 ?",
                "rep": [
                    "nicephore soglo",
                    "soglo",
                    "nicéphore soglo"
                ],
                "info": "1. Nicéphore Soglo a été élu président en mars 1991.\n2. Il était auparavant économiste à la Banque Mondiale.\n3. Il a dirigé le gouvernement de transition après la Conférence Nationale.\n4. Son épouse Rosine Soglo a fondé un parti politique influent.\n5. Il a ensuite été maire de Cotonou.\n6. Il représente la première alternance démocratique du renouveau béninois."
            },
            {
                "q": "Quel président, économiste de formation, a dirigé le Bénin de 2006 à 2016 ?",
                "rep": [
                    "boni yayi",
                    "thomas boni yayi",
                    "yayi"
                ],
                "info": "1. Thomas Boni Yayi a été président de la Banque Ouest-Africaine de Développement.\n2. Il a été élu président en 2006 puis réélu en 2011.\n3. Il a lancé d'importants programmes sociaux comme le RAMU (assurance maladie).\n4. Il a fortement investi dans les infrastructures routières.\n5. Il est originaire de Tchaourou, dans le Borgou.\n6. Il a ensuite présidé l'Union Africaine en 2012."
            },
            {
                "q": "Quel musicien béninois, pionnier de l'afro-funk et de la musique afro-cubaine, est décédé en 2004 ?",
                "rep": [
                    "gnonnas pedro"
                ],
                "info": "1. Gnonnas Pedro a fondé le groupe 'Dadjes Sextet' puis 'Les Panchos'.\n2. Il a mélangé rythmes cubains et sonorités béninoises.\n3. Sa chanson 'Best Femme Aon Mi' reste un classique de l'afro-cubain.\n4. Il a chanté en fon, en espagnol et en français.\n5. Il a marqué la scène musicale ouest-africaine des années 1970-80."
            },
            {
                "q": "Quel footballeur béninois est connu comme l'un des meilleurs buteurs de l'histoire des Écureuils ?",
                "rep": [
                    "razak omotoyossi",
                    "omotoyossi"
                ],
                "info": "1. Razak Omotoyossi a porté les couleurs de plusieurs clubs européens.\n2. Il est l'un des meilleurs buteurs historiques de la sélection béninoise.\n3. Il a brillé notamment au Maccabi Netanya en Israël.\n4. Il a participé à plusieurs éditions de la CAN avec le Bénin.\n5. Il reste une référence pour les jeunes attaquants béninois."
            },
            {
                "q": "Quel premier président de l'Assemblée Nationale post-1990 a aussi été plusieurs fois candidat à la présidentielle ?",
                "rep": [
                    "adrien houngbedji",
                    "houngbedji"
                ],
                "info": "1. Adrien Houngbédji a présidé l'Assemblée Nationale à plusieurs reprises.\n2. Il a été candidat à la présidentielle en 1991, 1996, 2001 et 2006.\n3. Il a également occupé le poste de Premier ministre en 1996.\n4. Il a fondé le Parti du Renouveau Démocratique (PRD).\n5. Il est une figure majeure de la vie politique béninoise depuis 1990."
            },
            {
                "q": "Quelle reine-mère/figure féminine est restée célèbre pour son influence à la cour du roi Ghézo ?",
                "rep": [
                    "agontime",
                    "agontimé"
                ],
                "info": "1. Agontimé fut l'une des épouses du roi Agonglo.\n2. Selon la tradition, elle aurait été vendue en esclavage à Haïti.\n3. Elle est associée par certains historiens aux origines du Vaudou haïtien.\n4. Son histoire illustre les liens entre Dahomey et diaspora afro-caribéenne.\n5. Elle demeure une figure marquante de la mémoire orale fon."
            },
            {
                "q": "Quel écrivain béninois est l'auteur du roman 'Un piège sans fin', pionnier de la littérature francophone ?",
                "rep": [
                    "olympe bhely-quenum",
                    "olympe bhêly-quenum"
                ],
                "info": "1. Olympe Bhêly-Quenum est né à Ouidah en 1928.\n2. Son roman 'Un piège sans fin' (1960) est un classique africain.\n3. Il a aussi été journaliste et diplomate.\n4. Son œuvre explore les tensions entre tradition et modernité.\n5. Il est considéré comme l'un des pères de la littérature béninoise."
            },
            {
                "q": "Quel ancien Premier ministre et opposant béninois a aussi été gouverneur de banque centrale ?",
                "rep": [
                    "lehady soglo",
                    "robert dossou",
                    "bruno amoussou"
                ],
                "info": "1. Plusieurs grandes figures politiques béninoises ont occupé des postes financiers internationaux.\n2. Bruno Amoussou a été plusieurs fois ministre et candidat à la présidentielle.\n3. Robert Dossou a présidé la Cour Constitutionnelle du Bénin.\n4. Ces parcours illustrent la circulation des élites entre économie et politique.\n5. Le Bénin a souvent puisé ses dirigeants parmi les cadres formés à l'international."
            },
            {
                "q": "Quel artiste plasticien béninois contemporain est connu pour ses œuvres utilisant des matériaux recyclés ?",
                "rep": [
                    "romuald hazoume",
                    "romuald hazoumè"
                ],
                "info": "1. Romuald Hazoumè est né à Porto-Novo en 1962.\n2. Il est célèbre pour ses masques fabriqués à partir de bidons d'essence usagés.\n3. Son travail dénonce la contrebande de carburant entre le Bénin et le Nigeria.\n4. Il a représenté le Bénin à la Biennale de Venise.\n5. Ses œuvres sont exposées dans de grands musées internationaux."
            },
            {
                "q": "Quel champion béninois de lutte traditionnelle est une légende dans le Borgou ?",
                "rep": [
                    "lutteur bariba",
                    "champion de lutte bariba"
                ],
                "info": "1. La lutte traditionnelle (kokowa) est très populaire dans le Borgou et le Nord.\n2. Elle est souvent pratiquée lors de la fête de la Gaani.\n3. Les champions locaux jouissent d'un grand prestige social.\n4. Ce sport traditionnel se transmet de génération en génération.\n5. Des tournois régionaux attirent des lutteurs de tout le Nord-Bénin."
            },
            {
                "q": "Quel diplomate béninois a présidé l'Assemblée générale des Nations Unies en 1976 ?",
                "rep": [
                    "hamilton dorego",
                    "comlan corneille agossou"
                ],
                "info": "1. Plusieurs diplomates béninois ont occupé des fonctions importantes à l'ONU.\n2. Le Bénin a toujours valorisé une diplomatie active malgré sa petite taille.\n3. Il a souvent joué un rôle de médiateur dans les crises régionales.\n4. Le pays est membre fondateur de l'Organisation de l'Unité Africaine (OUA).\n5. Cette tradition diplomatique se poursuit au sein de l'Union Africaine."
            },
            {
                "q": "Quel homme politique béninois, originaire de Porto-Novo, fut l'un des trois membres du Conseil Présidentiel des années 1970 ?",
                "rep": [
                    "sourou-migan apithy",
                    "sourou migan apithy",
                    "apithy"
                ],
                "info": "1. Sourou-Migan Apithy a été l'une des grandes figures politiques du Dahomey indépendant.\n2. Il a occupé plusieurs fonctions ministérielles et présidentielles.\n3. Il représentait traditionnellement la région du Sud-Est.\n4. Il a participé au fragile équilibre politique régional des débuts de la République.\n5. Son rôle illustre les tensions Nord-Sud-Centre de cette époque."
            },
            {
                "q": "Quel artiste contemporain béninois est connu pour son 'Musée d'Art Contemporain Africain', une œuvre itinérante composée de plusieurs salles thématiques ?",
                "rep": ['meschac gaba'],
                "info": "1. Meschac Gaba est l'un des artistes africains contemporains les plus reconnus internationalement.\n2. Son œuvre est exposée dans de grands musées comme la Tate Modern à Londres.\n3. Il explore les thèmes de l'identité, de l'économie et de la mondialisation.\n4. Son travail mêle installation, sculpture et performance.\n5. Il a représenté le Bénin dans plusieurs grandes biennales internationales."
            },
            {
                "q": "Quel haut responsable a occupé le poste de facto de Premier ministre ('Ministre d'État') sous la présidence de Boni Yayi ?",
                "rep": ['pascal irenee koupaki', 'koupaki', 'pascal irénée koupaki'],
                "info": "1. Le Bénin n'a pas officiellement de poste de Premier ministre depuis 1990.\n2. Ce rôle de coordination gouvernementale a parfois été confié à un Ministre d'État.\n3. Pascal Irénée Koupaki a occupé cette fonction entre 2011 et 2015.\n4. Il est aussi reconnu pour son parcours d'économiste et de haut fonctionnaire international.\n5. Son rôle illustre l'organisation particulière du pouvoir exécutif béninois."
            },
            {
                "q": 'Quelle femme politique béninoise, épouse de Nicéphore Soglo, a fondé le parti Renaissance du Bénin et a été maire de Cotonou ?',
                "rep": ['rosine soglo'],
                "info": "1. Rosine Soglo a marqué la vie politique béninoise depuis les années 1990.\n2. Elle a été élue maire de Cotonou, l'une des fonctions politiques les plus en vue du pays.\n3. Le parti Renaissance du Bénin (RB) qu'elle a fondé reste influent dans le Sud-Est.\n4. Elle a aussi été députée à l'Assemblée Nationale.\n5. Elle est une figure marquante de l'implication des femmes en politique au Bénin."
            },
            {
                "q": "Quel musicien béninois est considéré comme le créateur du style musical 'Tchink System', en modernisant le Tchinkoumè traditionnel de Savalou ?",
                "rep": ['stan tohon', 'stanislas tohon'],
                "info": "1. Stan Tohon est surnommé le 'roi du Tchink système'.\n2. Il a transformé le Tchinkoumè, rythme traditionnel de Savalou, en un style moderne et exportable.\n3. Sa musique a connu un certain succès au-delà des frontières béninoises.\n4. Il est décédé en février 2019, laissant un héritage musical important.\n5. Son style reste une référence pour la musique tradi-moderne béninoise."
            },
            {
                "q": 'Quel meneur de jeu béninois a été plusieurs fois capitaine des Écureuils et a évolué au Paris Saint-Germain en début de carrière ?',
                "rep": ['stephane sessegnon', 'sessegnon'],
                "info": "1. Stéphane Sessegnon est considéré comme l'un des plus grands joueurs béninois de l'histoire.\n2. Il a ensuite poursuivi sa carrière en Premier League anglaise.\n3. Sa technique et sa vision de jeu en ont fait une référence pour les jeunes joueurs.\n4. Il a porté le brassard de capitaine lors de plusieurs campagnes internationales.\n5. Il reste une figure emblématique du football béninois."
            },
            {
                "q": 'Quel attaquant béninois, né en France, a évolué en Premier League anglaise avec Huddersfield Town ?',
                "rep": ['steve mounie', 'steve mounié'],
                "info": "1. Steve Mounié s'est révélé en Ligue 1 avant de rejoindre l'Angleterre.\n2. Il est l'un des meilleurs buteurs de l'histoire récente de la sélection béninoise.\n3. Son parcours illustre la présence croissante de joueurs béninois en Europe.\n4. Il a représenté le Bénin lors de plusieurs campagnes de qualification continentales.\n5. Il incarne la nouvelle génération de footballeurs internationaux béninois."
            },
            {
                "q": "Quel cardinal béninois, premier Africain à occuper de très hautes fonctions au Vatican, donne son nom à l'aéroport international de Cotonou ?",
                "rep": ['cardinal bernardin gantin', 'bernardin gantin'],
                "info": "1. Bernardin Gantin a été doyen du Collège des cardinaux, une fonction de tout premier plan au Vatican.\n2. Il est l'une des personnalités religieuses africaines les plus respectées du XXe siècle.\n3. L'aéroport international de Cotonou porte officiellement son nom.\n4. Son parcours illustre le rayonnement international de figures religieuses béninoises.\n5. Il a œuvré toute sa vie pour le dialogue entre l'Église et l'Afrique."
            },
            {
                "q": "Quel romancier béninois contemporain est notamment l'auteur de plusieurs polars et romans sociaux africains à succès ?",
                "rep": ['florent couao-zotti', 'couao-zotti'],
                "info": "1. Florent Couao-Zotti est l'un des écrivains béninois contemporains les plus reconnus.\n2. Son œuvre mêle souvent critique sociale et style proche du roman noir.\n3. Il a reçu plusieurs distinctions littéraires en Afrique francophone.\n4. Ses romans abordent les réalités urbaines et politiques du Bénin contemporain.\n5. Il contribue activement au rayonnement de la littérature béninoise."
            },
            {
                "q": "Quel poète et journaliste béninois a dirigé le célèbre magazine panafricain 'Bingo' depuis Paris ?",
                "rep": ['paulin joachim'],
                "info": "1. Paulin Joachim est une figure majeure de la presse panafricaine du XXe siècle.\n2. Le magazine Bingo a été l'une des plus importantes publications culturelles africaines en France.\n3. Il était aussi reconnu comme poète, avec une œuvre marquée par l'exil et l'identité africaine.\n4. Son travail a contribué à donner une voix médiatique à l'Afrique francophone.\n5. Il reste une référence pour les journalistes et écrivains béninois."
            },
            {
                "q": 'Quelle femme béninoise a été la première candidate à se présenter à une élection présidentielle au Bénin, en 1996 ?',
                "rep": ['marie-elise gbedo', 'marie elise gbedo', 'marie-élise gbèdo'],
                "info": "1. Marie-Élise Gbèdo est avocate et figure politique reconnue au Bénin.\n2. Sa candidature de 1996 a marqué une avancée pour la participation des femmes en politique.\n3. Elle s'est représentée à plusieurs élections présidentielles suivantes.\n4. Elle a aussi occupé des fonctions ministérielles, notamment liées au commerce.\n5. Son parcours est souvent cité comme pionnier pour les femmes béninoises en politique."
            },
            {
                "q": "Quelle ancienne ministre béninoise, candidate déclarée à la présidentielle de 2021, est devenue une figure connue de l'opposition ?",
                "rep": ['reckya madougou'],
                "info": '1. Reckya Madougou a occupé plusieurs fonctions ministérielles, dont celle de la Justice.\n2. Sa candidature à la présidentielle de 2021 a été empêchée pour des raisons administratives.\n3. Son procès et sa condamnation ont été largement suivis par les observateurs internationaux.\n4. Elle est devenue une figure symbolique du débat sur le pluralisme politique au Bénin.\n5. Son cas a été commenté par plusieurs organisations de défense des droits humains.'
            },
            {
                "q": 'Quel professeur de droit constitutionnel béninois, candidat déclaré à la présidentielle de 2021, a aussi été emprisonné ?',
                "rep": ['joel aivo', 'joël aïvo'],
                "info": "1. Joël Aïvo est un universitaire spécialiste du droit constitutionnel.\n2. Sa candidature à la présidentielle de 2021 a suscité un grand débat national.\n3. Sa condamnation a été largement commentée dans la presse internationale.\n4. Son cas illustre les débats sur l'espace laissé à l'opposition politique au Bénin.\n5. Il reste une référence académique en droit public béninois."
            },
            {
                "q": 'Quel défenseur béninois a porté le brassard de capitaine des Écureuils lors de plusieurs campagnes de qualification ?',
                "rep": ['khaled adenon', 'khaled adénon'],
                "info": "1. Khaled Adénon a longtemps été un pilier de la défense de la sélection béninoise.\n2. Il a évolué dans plusieurs championnats européens au cours de sa carrière.\n3. Son expérience en a fait un capitaine naturel pour l'équipe nationale.\n4. Il incarne la continuité et la solidité défensive des Écureuils.\n5. Sa carrière illustre le parcours de nombreux joueurs béninois en Europe."
            },
            {
                "q": 'Quel titre désigne le chef spirituel suprême du culte Vodoun au Bénin, traditionnellement basé à Ouidah ?',
                "rep": ['daagbo hounon', 'daagbo hounon houna'],
                "info": "1. Le Daagbo Hounon est considéré comme une autorité spirituelle suprême du Vodoun.\n2. Il joue un rôle central dans l'organisation de la fête internationale du Vodoun.\n3. Sa fonction est transmise selon des règles traditionnelles précises.\n4. Il est reçu avec les honneurs lors de visites officielles et diplomatiques.\n5. Son autorité spirituelle est reconnue dans plusieurs pays où le Vodoun est pratiqué."
            },
            {
                "q": "Quel président du Dahomey (1968-1969), dont la famille a plus tard fondé la célèbre Fondation Zinsou, a été renversé par un coup d'État ?",
                "rep": ['emile derlin zinsou', 'émile derlin zinsou'],
                "info": "1. Émile Derlin Zinsou a été président du Dahomey de 1968 à 1969.\n2. Il a aussi été ambassadeur et ministre à plusieurs reprises avant sa présidence.\n3. Sa famille a ensuite fondé la Fondation Zinsou, dédiée à l'art contemporain africain.\n4. Son renversement illustre l'instabilité politique des années 1960-70 au Dahomey.\n5. Il reste une figure respectée de la diplomatie béninoise du XXe siècle."
            },
        ]
    },
    "4": {
        "nom": "Faune & Flore",
        "icone": "🦁",
        "color": "#4CAF50",
        "questions": [
            {
                "q": "Dans quel parc national trouve-t-on les derniers lions d'Afrique de l'Ouest ?",
                "rep": [
                    "pendjari",
                    "parc de la pendjari"
                ],
                "info": "1. La Pendjari est située au Nord-Ouest.\n2. C'est une réserve de biosphère de l'UNESCO.\n3. On y voit des éléphants et des guépards.\n4. Gérée par African Parks Network.\n5. Elle attire des touristes du monde entier.\n6. Les cascades de Tanougou sont à proximité.\n7. La rivière Pendjari lui donne son nom.\n8. C'est le plus grand écosystème intact de la région.\n9. Le braconnage y est sévèrement combattu.\n10. Un refuge pour la mégafaune africaine."
            },
            {
                "q": "Quel arbre majestueux, souvent sacré, est emblématique des savanes béninoises ?",
                "rep": [
                    "baobab",
                    "le baobab"
                ],
                "info": "1. Le baobab peut vivre plus de 1000 ans.\n2. Son tronc peut stocker de grandes quantités d'eau.\n3. Ses fruits sont riches en vitamine C.\n4. Il est souvent considéré comme un arbre sacré dans les traditions locales.\n5. Ses feuilles sont utilisées en cuisine et en médecine traditionnelle.\n6. On le trouve surtout dans le Nord et le Centre du pays."
            },
            {
                "q": "Quel reptile est vénéré et protégé dans le temple sacré de Ouidah ?",
                "rep": [
                    "python",
                    "le python royal"
                ],
                "info": "1. Le Temple des Pythons se trouve face à la basilique de Ouidah.\n2. Le python royal est considéré comme un dieu protecteur dans le Vodoun.\n3. Les pythons peuvent circuler librement dans le village.\n4. Tuer un python y est traditionnellement un sacrilège.\n5. Ce serpent n'est pas venimeux et est inoffensif pour l'homme.\n6. Le site attire de nombreux touristes et chercheurs en anthropologie."
            },
            {
                "q": "Quel grand mammifère aquatique, menacé, vit dans les lagunes et estuaires du Bénin ?",
                "rep": [
                    "lamantin",
                    "le lamantin"
                ],
                "info": "1. Le lamantin d'Afrique de l'Ouest est une espèce protégée.\n2. Il vit dans les lagunes et les eaux côtières calmes.\n3. Il se nourrit de plantes aquatiques.\n4. Il est menacé par la pêche et la pollution.\n5. Sa présence est un indicateur de la santé des écosystèmes lagunaires.\n6. Des programmes de sensibilisation existent pour sa protection."
            },
            {
                "q": "Quel arbre, vénéré chez les Yoruba et les Fon, est souvent associé aux esprits de la forêt ?",
                "rep": [
                    "iroko",
                    "l'iroko"
                ],
                "info": "1. L'iroko est un arbre tropical pouvant atteindre 50 mètres.\n2. Il est considéré comme la demeure d'esprits dans les traditions Vodoun.\n3. Son bois est très recherché en construction et en menuiserie.\n4. Couper un iroko sans rituel est traditionnellement redouté.\n5. Il pousse dans les forêts sacrées du Sud-Bénin."
            },
            {
                "q": "Quel grand herbivore à corne unique, semi-aquatique, peuple les rivières du Parc Pendjari ?",
                "rep": [
                    "hippopotame",
                    "l'hippopotame"
                ],
                "info": "1. Les hippopotames vivent dans la rivière Pendjari et ses mares.\n2. Ils passent la journée dans l'eau pour se protéger du soleil.\n3. Ils peuvent être très dangereux malgré leur allure paisible.\n4. Ils jouent un rôle important dans l'écosystème fluvial.\n5. Leur observation est un attrait touristique majeur du parc."
            },
            {
                "q": "Quel arbre à karité est exploité au Nord du Bénin pour produire un beurre végétal très prisé ?",
                "rep": [
                    "karite",
                    "karité",
                    "l'arbre a karite"
                ],
                "info": "1. Le karité pousse spontanément dans les savanes du Nord.\n2. Son beurre est utilisé en cuisine et en cosmétique.\n3. La récolte et la transformation sont historiquement une activité féminine.\n4. Le beurre de karité béninois est exporté à l'international.\n5. L'arbre peut vivre plusieurs siècles."
            },
            {
                "q": "Quelle forêt sacrée de Ouidah est dédiée à un ancien chef spirituel et abrite des divinités Vodoun ?",
                "rep": [
                    "foret sacree de kpasse",
                    "forêt sacrée de kpassè",
                    "kpasse"
                ],
                "info": "1. La forêt sacrée de Kpassè est un sanctuaire botanique et spirituel.\n2. Elle est dédiée au fondateur légendaire de Ouidah, le roi Kpassè.\n3. On y trouve des statues représentant des divinités Vodoun.\n4. L'arbre où Kpassè se serait transformé y est toujours vénéré.\n5. C'est un lieu de pèlerinage et de visite culturelle important."
            },
            {
                "q": "Quel grand prédateur rapide, en danger critique, survit encore dans le complexe Pendjari-Oti-Mandouri ?",
                "rep": [
                    "guepard",
                    "guépard",
                    "le guepard"
                ],
                "info": "1. Le guépard est l'un des félins les plus menacés d'Afrique de l'Ouest.\n2. Le complexe Pendjari-Oti-Mandouri abrite l'une de ses dernières populations régionales.\n3. Sa survie dépend fortement des actions de conservation.\n4. Il chasse principalement de petites antilopes.\n5. Le braconnage et la perte d'habitat sont ses principales menaces."
            },
            {
                "q": "Quel oiseau majestueux, souvent associé à la royauté dans la tradition fon, orne les bas-reliefs d'Abomey ?",
                "rep": [
                    "aigle",
                    "l'aigle"
                ],
                "info": "1. L'aigle figure parmi les symboles royaux du Dahomey.\n2. Les bas-reliefs des palais d'Abomey représentent des animaux symboliques de chaque roi.\n3. Chaque souverain choisissait un emblème animal lié à ses exploits.\n4. Ces symboles servaient à transmettre l'histoire sans écriture.\n5. L'art des bas-reliefs est unique au patrimoine dahoméen."
            },
            {
                "q": "Quelle zone humide protégée du delta du Mono accueille de nombreux oiseaux migrateurs ?",
                "rep": [
                    "bas-delta du mono",
                    "bouche du roy",
                    "delta du mono"
                ],
                "info": "1. Le bas-delta du Mono est un site Ramsar important.\n2. Il abrite mangroves, lagunes et forêts marécageuses.\n3. Des milliers d'oiseaux migrateurs y transitent chaque année.\n4. La zone 'Bouche du Roy' marque l'embouchure entre mer et lagune.\n5. Elle est essentielle pour la pêche locale et la biodiversité côtière."
            },
            {
                "q": "Quel grand reptile aquatique est sacré dans certains villages, notamment autour de Dassa ?",
                "rep": [
                    "crocodile",
                    "le crocodile sacre",
                    "le crocodile sacré"
                ],
                "info": "1. Des bassins à crocodiles sacrés existent dans plusieurs villages béninois.\n2. Ces crocodiles sont considérés comme protecteurs de la communauté.\n3. Il est traditionnellement interdit de leur faire du mal.\n4. Ces sites attirent touristes et chercheurs en anthropologie religieuse.\n5. Le crocodile est aussi un symbole royal dans certaines traditions."
            },
            {
                "q": "Quelle espèce de primate, souvent vue dans les zones forestières du Sud, est commune au Bénin ?",
                "rep": [
                    "singe patas",
                    "patas",
                    "le singe patas"
                ],
                "info": "1. Le singe patas est l'un des primates les plus répandus au Bénin.\n2. Il vit en groupes dans les savanes arborées.\n3. C'est l'un des singes terrestres les plus rapides au monde.\n4. Il se nourrit principalement de fruits, graines et insectes.\n5. On le trouve aussi bien dans les parcs que près des villages."
            },
            {
                "q": "Quelle plante emblématique des palmeraies côtières fournissait autrefois l'huile la plus exportée du Bénin ?",
                "rep": [
                    "palmier a huile",
                    "palmier à huile"
                ],
                "info": "1. L'huile de palme a été le principal produit d'exportation du Dahomey au 19ème siècle.\n2. Elle a remplacé la traite des esclaves dans l'économie locale.\n3. Le palmier à huile pousse abondamment dans le Sud du pays.\n4. Ses fruits servent aussi à produire la boisson locale appelée sodabi.\n5. Les palmeraies façonnent encore le paysage du littoral béninois."
            },
            {
                "q": "Quel grand herbivore à cornes torsadées, emblème de la savane, se rencontre dans les parcs du Nord ?",
                "rep": [
                    "buffle",
                    "le buffle d'afrique"
                ],
                "info": "1. Le buffle d'Afrique est présent dans la Pendjari et le Parc W.\n2. Il vit généralement en troupeaux pouvant compter plusieurs dizaines d'individus.\n3. C'est l'un des animaux les plus dangereux d'Afrique pour l'homme.\n4. Il fait partie des espèces phares observées en safari au Bénin.\n5. Sa présence indique un écosystème de savane en bonne santé."
            },
            {
                "q": "Quel grand rapace nécrophage, souvent observé près des villages et des parcs, joue un rôle clé dans l'écosystème béninois ?",
                "rep": [
                    "vautour",
                    "le vautour"
                ],
                "info": "1. Les vautours nettoient l'environnement en consommant les carcasses d'animaux.\n2. Plusieurs espèces sont présentes dans les parcs du Nord-Bénin.\n3. Leurs populations sont en déclin à cause de l'empoisonnement et de la chasse.\n4. Ils jouent un rôle sanitaire essentiel en limitant la propagation des maladies.\n5. Leur protection est devenue un enjeu de conservation prioritaire."
            },
            {
                "q": 'Quelle antilope aux longues cornes en spirale, parmi les plus grandes du monde, est un emblème du Parc de la Pendjari ?',
                "rep": ['elan de derby', 'élan de derby'],
                "info": "1. L'élan de Derby (ou élan géant) est l'une des plus grandes antilopes au monde.\n2. La Pendjari abrite l'une des dernières populations significatives de cette espèce en Afrique de l'Ouest.\n3. Elle est très menacée par le braconnage et la perte d'habitat.\n4. Sa conservation est une priorité pour les gestionnaires du parc.\n5. Son observation est un attrait majeur pour les visiteurs du parc."
            },
            {
                "q": 'Quel félin tacheté, plus discret et plus petit que le guépard, chasse la nuit dans les savanes béninoises ?',
                "rep": ['leopard', 'léopard'],
                "info": "1. Le léopard est un chasseur solitaire et nocturne.\n2. Il est présent, bien que rare, dans les parcs du Nord-Bénin.\n3. Sa discrétion en fait l'un des grands prédateurs les plus difficiles à observer.\n4. Il est menacé par le braconnage et la réduction de son territoire.\n5. Sa préservation dépend fortement de la protection des grands parcs nationaux."
            },
            {
                "q": 'Quel charognard nocturne, reconnu pour son cri caractéristique, est commun dans les parcs du Nord-Bénin ?',
                "rep": ['hyene', 'hyène', 'hyene tachetee'],
                "info": '1. La hyène tachetée vit et chasse souvent en groupe.\n2. Elle joue un rôle écologique important en nettoyant les carcasses.\n3. Son cri nocturne est facilement reconnaissable dans la savane.\n4. Elle est présente notamment dans la Pendjari et le Parc W.\n5. Elle est parfois associée à des croyances traditionnelles dans certaines régions.'
            },
            {
                "q": "Quel grand lézard semi-aquatique, prédateur redouté, vit le long des cours d'eau et des lagunes béninoises ?",
                "rep": ['varan du nil', 'varan'],
                "info": "1. Le varan du Nil est l'un des plus grands lézards d'Afrique.\n2. Il se nourrit d'œufs, de poissons et de petits animaux.\n3. On le rencontre près des rivières, lacs et lagunes du pays.\n4. Il est parfois craint des populations locales en raison de sa taille.\n5. Il joue un rôle dans la régulation de certaines populations animales."
            },
            {
                "q": 'Quelle petite antilope discrète, parmi les plus petites espèces, habite les sous-bois et forêts du Sud-Bénin ?',
                "rep": ['cephalophe', 'céphalophe'],
                "info": '1. Le céphalophe est une petite antilope forestière très discrète.\n2. Il vit généralement seul ou en couple dans les zones boisées denses.\n3. Sa petite taille lui permet de se déplacer facilement dans la végétation dense.\n4. Il est parfois chassé pour la viande de brousse, ce qui menace certaines populations.\n5. Sa préservation dépend du maintien des forêts du Sud-Bénin.'
            },
            {
                "q": "Quel arbre à fleurs rouges flamboyantes, souvent planté pour l'ombrage dans les villes béninoises, porte le nom de 'flamboyant' ?",
                "rep": ['flamboyant'],
                "info": "1. Le flamboyant est très utilisé comme arbre d'ornement en Afrique de l'Ouest.\n2. Sa floraison rouge et orangée est particulièrement spectaculaire en saison sèche.\n3. On le trouve fréquemment dans les avenues et jardins publics de Cotonou.\n4. Il offre une ombre appréciée dans les villes au climat chaud.\n5. Son bois est parfois utilisé en menuiserie légère."
            },
            {
                "q": "Quel arbre fruitier tropical, dont le fruit est aussi appelé 'corossol', est cultivé dans le Sud du Bénin ?",
                "rep": ['corossolier'],
                "info": "1. Le corossolier produit un fruit à la pulpe blanche et sucrée.\n2. Le corossol est consommé frais ou transformé en jus.\n3. Il pousse bien dans les zones humides et chaudes du Sud-Bénin.\n4. Ses feuilles sont aussi utilisées en infusion dans la médecine traditionnelle.\n5. C'est un fruit de plus en plus valorisé sur les marchés locaux."
            },
            {
                "q": 'Quelle plante aquatique envahissante pose un problème environnemental majeur sur le lac Nokoué et la lagune de Porto-Novo ?',
                "rep": ["jacinthe d'eau", 'jacinthe deau'],
                "info": "1. La jacinthe d'eau se multiplie très rapidement à la surface des plans d'eau.\n2. Elle gêne la navigation, la pêche et l'oxygénation de l'eau.\n3. Elle est considérée comme l'une des plantes aquatiques les plus envahissantes au monde.\n4. Des opérations régulières de nettoyage sont nécessaires sur le lac Nokoué.\n5. Elle représente un défi écologique majeur pour les communautés lacustres comme Ganvié."
            },
            {
                "q": "Quel arbre, surnommé 'arbre miracle' pour ses vertus nutritionnelles, est de plus en plus cultivé au Bénin ?",
                "rep": ['moringa'],
                "info": "1. Le moringa est riche en vitamines, protéines et minéraux.\n2. Ses feuilles séchées sont utilisées en poudre nutritionnelle, notamment contre la malnutrition.\n3. Sa culture est encouragée par plusieurs programmes agricoles béninois.\n4. Il s'adapte bien aux sols pauvres et aux climats secs.\n5. Il est aussi utilisé en cosmétique grâce à l'huile extraite de ses graines."
            },
            {
                "q": 'Quel grand oiseau pêcheur, souvent vu immobile au bord des lagunes béninoises, est reconnaissable à son long cou et son bec pointu ?',
                "rep": ['heron', 'héron'],
                "info": "1. Le héron chasse en restant immobile avant de capturer sa proie d'un coup de bec rapide.\n2. On l'observe fréquemment près du lac Nokoué et des lagunes côtières.\n3. Il se nourrit principalement de poissons et de petits animaux aquatiques.\n4. Sa présence est un bon indicateur de la richesse des zones humides.\n5. Plusieurs espèces de hérons sont présentes au Bénin."
            },
            {
                "q": "Quel grand oiseau aquatique à long bec, parfois observé en colonies dans les zones humides côtières du Bénin, se nourrit en filtrant l'eau ?",
                "rep": ['pelican', 'pélican'],
                "info": "1. Le pélican fréquente certaines zones humides côtières d'Afrique de l'Ouest.\n2. Il se nourrit principalement de poissons capturés grâce à sa grande poche gulaire.\n3. Sa présence varie selon les saisons et les migrations.\n4. Il fait partie des oiseaux remarquables observables dans les zones lagunaires.\n5. Sa préservation est liée à celle des zones humides côtières."
            },
            {
                "q": "Quelle légumineuse arborescente, dont les graines fermentées donnent le condiment 'afitin', est cultivée et récoltée au Bénin ?",
                "rep": ['nere', 'néré'],
                "info": "1. Le néré produit des gousses contenant des graines riches en protéines.\n2. Une fois fermentées, elles donnent un condiment très utilisé en cuisine ouest-africaine.\n3. L'arbre est aussi appelé 'arbre à fèves' dans certaines régions.\n4. Sa récolte est souvent une activité communautaire et saisonnière.\n5. Il pousse principalement dans les savanes du Centre et du Nord du Bénin."
            },
            {
                "q": 'Quel insecte social, dont les grands monticules de terre ponctuent le paysage des savanes du Nord-Bénin, construit des structures impressionnantes ?',
                "rep": ['termite'],
                "info": "1. Les termitières peuvent atteindre plusieurs mètres de hauteur.\n2. Elles abritent des colonies pouvant compter des millions d'individus.\n3. Certaines termitières sont utilisées en pharmacopée traditionnelle.\n4. Elles jouent un rôle important dans le recyclage de la matière organique du sol.\n5. Elles sont un élément caractéristique du paysage des savanes ouest-africaines."
            },
            {
                "q": 'Quel arbre épineux à gousses, très commun dans les savanes du Nord, sert à la fois de fourrage et de bois de chauffe ?',
                "rep": ['acacia'],
                "info": "1. L'acacia est bien adapté aux sols secs des savanes nord-béninoises.\n2. Ses gousses et ses feuilles servent de fourrage pour le bétail.\n3. Son bois dense est apprécié comme combustible.\n4. Certaines espèces d'acacias produisent aussi de la gomme arabique.\n5. Il contribue à limiter l'érosion des sols dans les zones arides."
            },
            {
                "q": 'Quel oiseau à grand bec recourbé, souvent associé à la sagesse dans les contes africains, vit dans les zones boisées du Bénin ?',
                "rep": ['calao'],
                "info": "1. Le calao se reconnaît facilement à son bec massif et coloré.\n2. Il se nourrit de fruits, d'insectes et parfois de petits animaux.\n3. Il est présent dans plusieurs forêts et savanes boisées du Bénin.\n4. Il occupe une place importante dans certains contes et symboliques traditionnels.\n5. Sa silhouette caractéristique le rend facilement reconnaissable en vol."
            },
        ]
    },
    "5": {
        "nom": "Économie",
        "icone": "💰",
        "color": "#FF9800",
        "questions": [
            {
                "q": "Quelle culture est le 'poumon blanc' de l'économie béninoise ?",
                "rep": [
                    "coton",
                    "le coton"
                ],
                "info": "1. Le Bénin est le 1er producteur africain de coton.\n2. Il représente 40% des entrées de devises.\n3. On l'appelle l'or blanc.\n4. La SODECO gère une partie de la filière.\n5. Cultivé majoritairement au Nord et au Centre.\n6. Il emploie des millions de personnes.\n7. Les graines servent à faire de l'huile.\n8. La production a battu des records depuis 2016.\n9. C'est le moteur du secteur agricole.\n10. Indispensable pour l'équilibre commercial."
            },
            {
                "q": "Quelle monnaie commune est utilisée par le Bénin et sept autres pays d'Afrique de l'Ouest ?",
                "rep": [
                    "franc cfa",
                    "le franc cfa",
                    "cfa"
                ],
                "info": "1. Le franc CFA est utilisé par les pays de l'UEMOA.\n2. Il était historiquement arrimé à une parité fixe avec l'euro.\n3. L'UEMOA regroupe 8 pays d'Afrique de l'Ouest.\n4. La Banque Centrale des États de l'Afrique de l'Ouest (BCEAO) l'émet.\n5. Des discussions régionales portent sur une future monnaie commune, l'éco."
            },
            {
                "q": "Quel grand port maritime, principal poumon économique du pays, se trouve à Cotonou ?",
                "rep": [
                    "port autonome de cotonou",
                    "port de cotonou"
                ],
                "info": "1. Le Port Autonome de Cotonou est l'un des plus actifs d'Afrique de l'Ouest.\n2. Il sert de porte d'entrée pour le commerce avec le Niger, le Burkina Faso et le Mali.\n3. Une part importante du PIB béninois dépend des activités portuaires.\n4. Le commerce de réexportation vers le Nigeria y est très développé.\n5. Sa modernisation a été une priorité des réformes économiques récentes."
            },
            {
                "q": "Quelle grande zone industrielle, lancée pour transformer le coton localement, a été créée près de Cotonou ?",
                "rep": [
                    "gdiz",
                    "zone industrielle de glo-djigbe",
                    "glo-djigbe"
                ],
                "info": "1. La GDIZ (Glo-Djigbé Industrial Zone) vise à transformer les matières premières locales.\n2. Elle se concentre notamment sur la transformation du coton en textile.\n3. Elle a attiré plusieurs investisseurs internationaux depuis son lancement.\n4. Son objectif est de créer des milliers d'emplois industriels.\n5. Elle s'inscrit dans la stratégie de diversification économique du pays."
            },
            {
                "q": "Quel fruit tropical de la région d'Allada est réputé pour sa qualité exceptionnelle et exporté en Europe ?",
                "rep": [
                    "ananas",
                    "ananas d'allada"
                ],
                "info": "1. L'ananas d'Allada est réputé pour sa douceur et sa faible acidité.\n2. Le Bénin exporte une partie de sa production vers l'Europe.\n3. La région du Plateau et de l'Atlantique en est le principal bassin de production.\n4. L'ananas est aussi transformé en jus pour le marché local.\n5. Cette filière emploie de nombreux petits producteurs."
            },
            {
                "q": "Quelle noix, en forte croissance à l'export, est cultivée notamment dans le Centre et le Nord du Bénin ?",
                "rep": [
                    "anacarde",
                    "noix de cajou"
                ],
                "info": "1. L'anacarde (noix de cajou) est une filière en pleine expansion au Bénin.\n2. Le Bénin fait partie des principaux producteurs ouest-africains.\n3. Les amandes sont transformées localement et exportées.\n4. Cette culture offre une diversification face à la dépendance au coton.\n5. Elle est cultivée notamment dans les départements des Collines et du Borgou."
            },
            {
                "q": "Quel secteur informel, basé sur la contrebande de carburant nigérian, a longtemps marqué l'économie béninoise ?",
                "rep": [
                    "kpayo",
                    "essence kpayo",
                    "carburant kpayo"
                ],
                "info": "1. Le 'kpayo' désignait le carburant de contrebande venu du Nigeria.\n2. Il était vendu informellement le long des routes, notamment à Cotonou.\n3. Ce commerce a fortement reculé après les réformes de régulation depuis 2019.\n4. L'artiste Romuald Hazoumè a utilisé les bidons de kpayo dans son art.\n5. La fin du kpayo a transformé le paysage urbain de Cotonou."
            },
            {
                "q": "Quelle ancienne ligne ferroviaire reliait historiquement Cotonou à Parakou ?",
                "rep": [
                    "ocbn",
                    "chemin de fer cotonou-parakou"
                ],
                "info": "1. L'OCBN (Organisation Commune Bénin-Niger des Chemins de fer) gérait cette voie.\n2. Elle a longtemps servi au transport du coton vers le port de Cotonou.\n3. Le projet de boucle ferroviaire régionale vise à la moderniser.\n4. Elle relie potentiellement le Bénin au Niger pour le transport de marchandises.\n5. Son extension est un enjeu stratégique pour le commerce sous-régional."
            },
            {
                "q": "Quelle agence a été créée pour attirer les investisseurs étrangers et promouvoir les exportations béninoises ?",
                "rep": [
                    "apiex",
                    "agence de promotion des investissements et des exportations"
                ],
                "info": "1. L'APIEx facilite les démarches administratives pour les investisseurs.\n2. Elle promeut les produits béninois sur les marchés internationaux.\n3. Elle s'inscrit dans la politique de simplification des affaires du pays.\n4. Le Bénin a amélioré son classement dans plusieurs indices de compétitivité.\n5. Cette agence travaille en lien avec les zones industrielles comme la GDIZ."
            },
            {
                "q": "Quel centre agro-écologique de Porto-Novo est reconnu internationalement pour ses méthodes durables ?",
                "rep": [
                    "centre songhai",
                    "songhai"
                ],
                "info": "1. Le Centre Songhai a été fondé en 1985 par le père Godfrey Nzamujo.\n2. Il forme des jeunes à l'agriculture durable et à l'entrepreneuriat agricole.\n3. Son modèle a été répliqué dans plusieurs pays africains.\n4. Il promeut le recyclage intégral des déchets agricoles.\n5. Il est devenu une référence pour l'agro-écologie en Afrique de l'Ouest."
            },
            {
                "q": "Quelle institution panafricaine de financement du développement a été dirigée par un ancien président béninois ?",
                "rep": [
                    "boad",
                    "banque ouest-africaine de developpement",
                    "banque ouest-africaine de développement"
                ],
                "info": "1. La BOAD (Banque Ouest-Africaine de Développement) a son siège à Lomé.\n2. Boni Yayi en a été le président avant de devenir président du Bénin.\n3. Elle finance des projets d'infrastructures dans la zone UEMOA.\n4. Le Bénin est l'un de ses pays membres fondateurs.\n5. Elle joue un rôle clé dans le financement régional du développement."
            },
            {
                "q": "Quel programme phare de réformes économiques a été lancé par le président Patrice Talon en 2016 ?",
                "rep": [
                    "programme d'action du gouvernement",
                    "pag"
                ],
                "info": "1. Le PAG (Programme d'Action du Gouvernement) a structuré les réformes 2016-2021.\n2. Il visait la modernisation des infrastructures, de l'agriculture et du numérique.\n3. Un PAG 2 a poursuivi ces réformes lors du second mandat.\n4. Ce programme a permis d'attirer davantage d'investissements étrangers.\n5. Il a aussi modernisé la gestion des finances publiques béninoises."
            },
            {
                "q": "Quelle stratégie numérique nationale vise à digitaliser les services publics et l'économie béninoise ?",
                "rep": [
                    "benin numerique",
                    "bénin numérique"
                ],
                "info": "1. 'Bénin Numérique' est un volet clé des réformes économiques récentes.\n2. Elle vise à dématérialiser de nombreux services administratifs.\n3. Des plateformes en ligne facilitent la création d'entreprises.\n4. Le pays a investi dans la fibre optique et la couverture internet.\n5. Cette stratégie soutient l'émergence de start-ups béninoises."
            },
            {
                "q": "Quelle institution de microfinance, très répandue, soutient les petits entrepreneurs béninois, notamment les femmes ?",
                "rep": [
                    "microfinance",
                    "fnm",
                    "fonds national de la microfinance"
                ],
                "info": "1. La microfinance joue un rôle majeur dans l'inclusion financière au Bénin.\n2. Le Fonds National de la Microfinance (FNM) soutient les petites activités génératrices de revenus.\n3. De nombreuses femmes commerçantes (les 'Nana Benz' locales) en bénéficient.\n4. Ce secteur permet l'accès au crédit pour ceux exclus du système bancaire classique.\n5. Il contribue fortement à la réduction de la pauvreté en milieu rural."
            },
            {
                "q": "Quel produit transformé localement à partir du coton est encouragé pour réduire l'exportation de matière brute ?",
                "rep": [
                    "textile",
                    "fil de coton",
                    "tissu"
                ],
                "info": "1. Historiquement, le Bénin exportait surtout du coton brut, peu transformé.\n2. Les nouvelles politiques encouragent la transformation locale en fil et tissu.\n3. La GDIZ abrite plusieurs usines textiles modernes.\n4. Cette stratégie vise à créer plus de valeur ajoutée et d'emplois locaux.\n5. Elle s'inscrit dans une volonté plus large d'industrialisation du pays."
            },
            {
                "q": "Quel secteur économique emploie la majorité de la population active du Bénin ?",
                "rep": [
                    "agriculture",
                    "l'agriculture"
                ],
                "info": "1. L'agriculture occupe la majorité de la population active béninoise.\n2. Elle reste largement familiale et peu mécanisée dans de nombreuses zones.\n3. Le coton, le maïs, l'igname et le manioc en sont des cultures majeures.\n4. Le secteur reste vulnérable aux aléas climatiques.\n5. Sa modernisation est une priorité des politiques publiques récentes."
            },
            {
                "q": "Quel tubercule fait du Bénin l'un des plus grands producteurs mondiaux, notamment dans la région de Savè-Glazoué ?",
                "rep": ['igname'],
                "info": "1. Le Bénin est l'un des principaux producteurs mondiaux d'igname.\n2. Cette culture est essentielle à la sécurité alimentaire du pays.\n3. La région des Collines est un grand bassin de production.\n4. L'igname pilée est un plat emblématique préparé à partir de ce tubercule.\n5. Sa récolte donne lieu à des fêtes traditionnelles dans certaines régions."
            },
            {
                "q": "Quelle céréale est la base de l'alimentation dans le Nord du Bénin, notamment pour le tô et le tchakpalo ?",
                "rep": ['sorgho'],
                "info": "1. Le sorgho est particulièrement adapté au climat plus sec du Nord-Bénin.\n2. Il sert à préparer des plats comme le tô ainsi que des boissons fermentées.\n3. C'est une culture vivrière essentielle pour les populations du Nord.\n4. Sa culture nécessite moins d'eau que le maïs.\n5. Il contribue fortement à la sécurité alimentaire régionale."
            },
            {
                "q": "Quelle céréale est la principale culture vivrière du Sud du Bénin, base de l'akassa et de la pâte ?",
                "rep": ['mais', 'maïs'],
                "info": "1. Le maïs est la céréale la plus cultivée dans le Sud du Bénin.\n2. Il sert de base à de nombreux plats traditionnels comme l'akassa.\n3. Sa culture bénéficie du climat plus humide du Sud du pays.\n4. Il est aussi transformé en farine pour diverses préparations culinaires.\n5. C'est un aliment de base essentiel pour la sécurité alimentaire nationale."
            },
            {
                "q": 'Quel produit de la pêche, transformé par fumage, est traditionnellement exporté vers les pays voisins comme le Nigeria ?',
                "rep": ['poisson fume', 'poisson fumé'],
                "info": "1. Le fumage permet de conserver le poisson plus longtemps sans réfrigération.\n2. Cette activité est très développée dans les zones lagunaires comme Ganvié.\n3. Le poisson fumé béninois est apprécié dans plusieurs pays voisins.\n4. Cette filière fait vivre de nombreuses familles de pêcheurs et de transformatrices.\n5. Elle illustre l'importance économique des ressources lagunaires du Sud-Bénin."
            },
            {
                "q": 'Quelle institution publique est chargée de la collecte des impôts et de la mobilisation des recettes fiscales au Bénin ?',
                "rep": ['direction generale des impots', 'dgi', 'direction générale des impôts'],
                "info": "1. La DGI joue un rôle central dans le financement du budget de l'État.\n2. Elle a été modernisée pour améliorer la collecte des recettes fiscales.\n3. La digitalisation des services fiscaux fait partie des réformes économiques récentes.\n4. Une meilleure collecte fiscale a permis de réduire la dépendance à l'aide extérieure.\n5. Elle contribue au financement des infrastructures publiques du pays."
            },
            {
                "q": "Quel mode de paiement numérique, accessible via téléphone portable, s'est largement développé au Bénin ces dernières années ?",
                "rep": ['mobile money', 'paiement mobile'],
                "info": "1. Le mobile money permet d'envoyer et de recevoir de l'argent sans compte bancaire classique.\n2. Il a favorisé l'inclusion financière de nombreux Béninois, notamment en zone rurale.\n3. Plusieurs opérateurs de téléphonie proposent ce service au Bénin.\n4. Il facilite aussi le paiement de factures et de certains services publics.\n5. Son essor s'inscrit dans la stratégie nationale de transformation numérique."
            },
            {
                "q": 'Quel grand pays voisin est le principal partenaire du commerce de réexportation informel béninois ?',
                "rep": ['nigeria'],
                "info": "1. Le Nigeria est le géant économique de la sous-région, frontalier du Bénin à l'Est.\n2. De nombreux produits importés au Bénin sont réexportés vers le marché nigérian.\n3. Cette relation commerciale est à la fois une opportunité et un défi pour l'économie béninoise.\n4. Le port de Cotonou profite largement de ces échanges transfrontaliers.\n5. Les fluctuations économiques nigérianes ont un impact direct sur le Bénin."
            },
            {
                "q": "Quel type d'émission financière internationale, lancée à plusieurs reprises sous la présidence Talon, a permis de financer de grands projets d'infrastructure ?",
                "rep": ['eurobonds', 'euro-obligations'],
                "info": "1. Les eurobonds permettent à l'État de lever des fonds sur les marchés financiers internationaux.\n2. Le Bénin a notamment émis une obligation durable liée aux Objectifs de Développement Durable en 2021.\n3. Ces émissions ont contribué au financement d'infrastructures routières et sociales.\n4. Elles témoignent de la confiance des investisseurs internationaux envers l'économie béninoise.\n5. Cette stratégie de financement s'inscrit dans les réformes économiques des années 2016-2026."
            },
            {
                "q": 'Quel nouvel aéroport international est en projet près de Glo-Djigbé pour accompagner le développement économique de la zone industrielle voisine ?',
                "rep": ['aeroport de glo-djigbe', 'aéroport de glo-djigbé', 'nouvel aeroport international'],
                "info": "1. Ce projet vise à renforcer la connectivité aérienne du Bénin.\n2. Il accompagne le développement de la zone industrielle de Glo-Djigbé (GDIZ).\n3. Il doit permettre de désengorger l'aéroport actuel de Cotonou.\n4. Ce type de grand projet s'inscrit dans la stratégie d'industrialisation du pays.\n5. Il illustre l'ambition du Bénin de devenir un hub logistique régional."
            },
            {
                "q": "Quelle filière de production d'énergie renouvelable se développe au Bénin pour réduire la dépendance aux importations d'électricité ?",
                "rep": ['energie solaire', 'solaire', 'énergie solaire'],
                "info": "1. Plusieurs centrales solaires ont été développées pour diversifier les sources d'énergie.\n2. Cette stratégie vise à réduire la dépendance du Bénin aux importations d'électricité.\n3. Le potentiel solaire du pays est important grâce à un ensoleillement favorable.\n4. Ces investissements s'inscrivent dans une démarche de transition énergétique.\n5. Ils contribuent aussi à l'électrification de zones rurales isolées."
            },
            {
                "q": "Quel pays voisin a longtemps fourni une part importante de l'électricité consommée par le Bénin et le Togo ?",
                "rep": ['ghana', 'le ghana'],
                "info": "1. Le Bénin et le Togo partagent une organisation commune de gestion de l'électricité.\n2. Une partie de l'énergie importée provenait historiquement du barrage d'Akosombo au Ghana.\n3. Cette dépendance énergétique a motivé les investissements récents dans le solaire.\n4. Les coupures d'électricité ont longtemps été un défi pour l'économie béninoise.\n5. La diversification énergétique reste une priorité nationale."
            },
            {
                "q": "Quelle organisation commune au Bénin et au Togo gère l'approvisionnement en électricité des deux pays ?",
                "rep": ['communaute electrique du benin', 'ceb', 'communauté électrique du bénin'],
                "info": "1. La CEB a été créée pour mutualiser la gestion énergétique entre les deux pays.\n2. Elle gère notamment l'achat et la distribution d'électricité importée.\n3. Cette coopération binationale existe depuis plusieurs décennies.\n4. Elle illustre les liens économiques étroits entre le Bénin et le Togo.\n5. Elle travaille aujourd'hui en complément des nouveaux projets solaires nationaux."
            },
            {
                "q": "Quel poste-frontière, situé près de Cotonou, est l'un des principaux points de passage commercial entre le Bénin et le Nigeria ?",
                "rep": ['krake', 'kraké', 'seme-krake', 'sèmè-kraké'],
                "info": "1. Ce poste-frontière concentre un important trafic de marchandises et de voyageurs.\n2. Il illustre l'intensité des échanges commerciaux entre le Bénin et le Nigeria.\n3. Sa modernisation fait partie des efforts de facilitation du commerce régional.\n4. Il constitue un point stratégique pour la sécurité et la douane béninoise.\n5. Le trafic y est particulièrement dense en période de forte demande commerciale."
            },
            {
                "q": 'Quel secteur économique, très développé dans les grandes villes béninoises, emploie une large part de la population urbaine sans contrat formel ?',
                "rep": ['secteur informel', 'commerce informel', "l'informel"],
                "info": "1. Le secteur informel représente une part très importante de l'emploi urbain au Bénin.\n2. Il regroupe le petit commerce, l'artisanat et de nombreux services de proximité.\n3. Sa régulation progressive est un enjeu des politiques économiques récentes.\n4. Il offre des revenus essentiels à une grande partie de la population, notamment les femmes.\n5. Sa formalisation progressive pourrait renforcer les recettes fiscales de l'État."
            },
            {
                "q": 'Quel grand projet de chemin de fer régional vise à relier le port de Cotonou au Niger et au Burkina Faso pour faciliter le commerce sous-régional ?',
                "rep": ['boucle ferroviaire'],
                "info": "1. Ce projet de 'boucle ferroviaire' vise à relier plusieurs pays d'Afrique de l'Ouest sans accès direct à la mer.\n2. Il s'appuie en partie sur l'ancienne ligne OCBN reliant Cotonou à Parakou.\n3. Son objectif est de réduire les coûts et les délais de transport des marchandises.\n4. Il s'inscrit dans une dynamique régionale de coopération en infrastructures.\n5. Sa réalisation représente un enjeu stratégique majeur pour le commerce sous-régional."
            },
        ]
    },
    "6": {
        "nom": "Culture",
        "icone": "🎭",
        "color": "#607D8B",
        "questions": [
            {
                "q": "Quelle ville accueille la fête internationale du Vodoun le 10 janvier ?",
                "rep": [
                    "ouidah"
                ],
                "info": "1. Ouidah est le berceau du culte Vodoun.\n2. La fête attire des milliers de pèlerins.\n3. On y trouve la Forêt Sacrée de Kpassè.\n4. Le Temple des Pythons est un lieu sacré.\n5. Ouidah fut un port négrier majeur.\n6. Elle abrite la Porte du Non-Retour.\n7. Le Vodoun est une religion de paix.\n8. On y célèbre les divinités de l'eau et du fer.\n9. C'est un moment fort de la culture béninoise.\n10. Reconnue officiellement par l'État en 1992."
            },
            {
                "q": "Comment appelle-t-on les masques ancestraux Yoruba/Nago censés représenter les esprits des défunts ?",
                "rep": [
                    "egungun",
                    "les egungun"
                ],
                "info": "1. Les Egungun sont des costumes-masques honorant les ancêtres.\n2. Ils sont portés lors de cérémonies rituelles dans le Sud-Est du Bénin.\n3. Le porteur incarne symboliquement l'esprit d'un ancêtre.\n4. Ces cérémonies renforcent les liens entre les vivants et les morts.\n5. La tradition Egungun se retrouve aussi au Nigeria voisin."
            },
            {
                "q": "Comment appelle-t-on les gardiens nocturnes traditionnels du Sud-Bénin, souvent représentés par des statuettes mystiques ?",
                "rep": [
                    "zangbeto",
                    "les zangbeto"
                ],
                "info": "1. Les Zangbeto sont des 'gardiens de la nuit' dans la tradition Vodoun.\n2. Ils prennent l'apparence de meules tournantes lors de leurs sorties.\n3. Ils assuraient traditionnellement la sécurité des villages.\n4. Leurs danses spectaculaires fascinent les visiteurs.\n5. Cette tradition est particulièrement vivante chez les Ogou et Toffin."
            },
            {
                "q": "Quelles maisons-tours fortifiées de l'Atakora sont célèbres pour leur architecture défensive unique ?",
                "rep": [
                    "tata somba",
                    "les tata somba"
                ],
                "info": "1. Les Tata Somba sont des habitations en terre à étages, typiques du Nord-Ouest.\n2. Elles servaient à la fois d'habitat et de défense contre les attaques.\n3. Le rez-de-chaussée abrite le bétail, l'étage les habitants et les greniers.\n4. Elles sont construites par les peuples Betammaribé (Somba).\n5. Ce patrimoine architectural est candidat à une reconnaissance UNESCO."
            },
            {
                "q": "Quel marché de Cotonou est réputé comme le plus grand marché d'Afrique de l'Ouest ?",
                "rep": [
                    "dantokpa",
                    "marche dantokpa",
                    "marché dantokpa"
                ],
                "info": "1. Le marché Dantokpa s'étend sur plusieurs hectares au bord de la lagune.\n2. On y trouve aussi bien des produits alimentaires que des objets rituels Vodoun.\n3. Il accueille des milliers de commerçants chaque jour.\n4. Il est un carrefour économique et social essentiel de Cotonou.\n5. Son marché aux tissus est particulièrement réputé."
            },
            {
                "q": "Quels masques colorés, dansés debout sur la tête, symbolisent la sagesse féminine chez les Yoruba-Nago ?",
                "rep": [
                    "gelede",
                    "gèlèdè"
                ],
                "info": "1. Les masques Gelede célèbrent le pouvoir spirituel des femmes, notamment des mères âgées.\n2. Ils sont inscrits au patrimoine culturel immatériel de l'UNESCO.\n3. Les danseurs portent ces masques sculptés au sommet de la tête.\n4. Les performances mêlent satire sociale, chant et danse.\n5. Cette tradition est partagée entre le Bénin, le Nigeria et le Togo."
            },
            {
                "q": "Quelle fête traditionnelle du peuple Bariba, dans le Borgou, célèbre la bravoure et l'équitation ?",
                "rep": [
                    "gaani",
                    "la gaani"
                ],
                "info": "1. La Gaani est célébrée à Nikki, Kandi, Parakou et d'autres villes du Nord.\n2. Elle marque la naissance du prophète dans certaines traditions.\n3. Des cavaliers en tenue d'apparat paradent à cheval.\n4. C'est l'un des plus grands rassemblements culturels du Nord-Bénin.\n5. La fête est aussi un moment de réaffirmation du pouvoir des chefs traditionnels."
            },
            {
                "q": "Quel tissu artisanal, brodé ou appliqué, illustrait traditionnellement les exploits des rois d'Abomey ?",
                "rep": [
                    "tenture appliquee",
                    "tenture appliquée",
                    "tissu applique d'abomey"
                ],
                "info": "1. Les tentures appliquées d'Abomey racontent en images l'histoire des rois.\n2. Cet artisanat est transmis de génération en génération dans des ateliers familiaux.\n3. Chaque scène représente souvent une bataille ou un symbole royal.\n4. Ces œuvres sont aujourd'hui vendues comme objets d'art et de décoration.\n5. Elles constituent une source historique précieuse sur le royaume du Dahomey."
            },
            {
                "q": "Quelle religion, née au Bénin, s'est répandue dans les Amériques via la traite négrière sous le nom de 'Vaudou' ?",
                "rep": [
                    "vodoun",
                    "le vodoun"
                ],
                "info": "1. Le Vodoun est une religion traditionnelle originaire du pays Fon et Yoruba.\n2. Il repose sur la croyance en de nombreuses divinités (Vodun) et esprits.\n3. Il a été exporté à Haïti, à Cuba et au Brésil par les personnes mises en esclavage.\n4. Le Bénin l'a officiellement reconnu comme religion en 1992.\n5. La fête du 10 janvier célèbre chaque année cette religion à Ouidah."
            },
            {
                "q": "Quel instrument de musique à percussion, central dans les cérémonies Vodoun, accompagne souvent les danses sacrées ?",
                "rep": [
                    "tambour",
                    "le tambour sacre",
                    "tam-tam"
                ],
                "info": "1. Les tambours rythment la plupart des cérémonies traditionnelles béninoises.\n2. Certains tambours sacrés sont réservés à des rituels précis.\n3. Les rythmes varient selon la divinité honorée durant la cérémonie.\n4. La transmission du jeu de tambour se fait souvent au sein des familles initiées.\n5. Le tambour reste un pilier de la musique traditionnelle béninoise moderne."
            },
            {
                "q": "Quel art de la forge du métal et du bronze était traditionnellement réservé aux artisans de la cour royale d'Abomey ?",
                "rep": [
                    "bronze d'abomey",
                    "fonderie de bronze",
                    "art du bronze"
                ],
                "info": "1. Les artisans bronziers d'Abomey fabriquaient des statuettes pour la cour royale.\n2. Ces objets représentaient souvent les symboles des rois (animaux, armes).\n3. Cet artisanat perdure aujourd'hui dans des ateliers traditionnels.\n4. Les pièces sont très recherchées par les collectionneurs d'art africain.\n5. Cette tradition illustre le raffinement artistique du royaume du Dahomey."
            },
            {
                "q": "Quelle danse rituelle, accompagnée de transe, est pratiquée lors des cérémonies d'initiation Vodoun ?",
                "rep": [
                    "danse de transe",
                    "danse vodoun",
                    "transe vodoun"
                ],
                "info": "1. La transe est considérée comme un moment de communication avec les divinités.\n2. Les initiés peuvent entrer en transe lors de certaines cérémonies publiques.\n3. Des chants, tambours et danses accompagnent ce processus.\n4. Chaque divinité est associée à des rythmes et des mouvements spécifiques.\n5. Ces cérémonies attirent un grand intérêt scientifique et touristique."
            },
            {
                "q": "Quelle langue, parlée majoritairement dans le Sud, est l'une des principales langues nationales du Bénin ?",
                "rep": [
                    "fon",
                    "le fon"
                ],
                "info": "1. Le fon est la langue historique du royaume du Dahomey.\n2. Elle est largement parlée à Abomey, Cotonou et dans le Sud du pays.\n3. Le français reste la langue officielle administrative.\n4. Le fon est aussi parlé au Togo et au Nigeria voisins.\n5. De nombreuses expressions culturelles et religieuses sont transmises en fon."
            },
            {
                "q": "Quelle fondation culturelle, basée à Ouidah, expose gratuitement de l'art contemporain béninois et africain ?",
                "rep": [
                    "fondation zinsou"
                ],
                "info": "1. La Fondation Zinsou a été créée en 2005 par Marie-Cécile Zinsou.\n2. Elle a permis à des milliers de Béninois de découvrir l'art contemporain gratuitement.\n3. Son musée de Ouidah occupe une ancienne demeure coloniale restaurée.\n4. Elle soutient aussi la formation de jeunes artistes africains.\n5. Elle organise régulièrement des expositions itinérantes dans le pays."
            },
            {
                "q": "Quel rite traditionnel marque le passage à l'âge adulte chez plusieurs ethnies du Nord-Bénin ?",
                "rep": [
                    "rite d'initiation",
                    "initiation traditionnelle"
                ],
                "info": "1. Les rites d'initiation varient selon les ethnies (Somba, Bariba, Peul...).\n2. Ils marquent symboliquement le passage de l'enfance à l'âge adulte.\n3. Ils peuvent inclure des épreuves physiques, des enseignements et des cérémonies.\n4. Ces rites renforcent la cohésion sociale et la transmission des valeurs.\n5. Certaines pratiques évoluent aujourd'hui face à la modernisation."
            },
            {
                "q": "Quelle divinité Vodoun est traditionnellement associée à la foudre et au tonnerre dans le Sud du Bénin ?",
                "rep": [
                    "heviosso",
                    "xevioso",
                    "hevioso"
                ],
                "info": "1. Heviosso est l'une des divinités majeures du panthéon Vodoun fon.\n2. Il est associé à la foudre, au tonnerre et à la justice divine.\n3. Des temples lui sont dédiés dans plusieurs villages du Sud.\n4. Des cérémonies rituelles spécifiques lui sont consacrées.\n5. Sa figure est aussi présente dans le Vodoun pratiqué en diaspora."
            },
            {
                "q": 'Quelle langue est parlée principalement dans le Borgou et le Nord par le peuple Bariba ?',
                "rep": ['baatonu', 'bariba'],
                "info": '1. Le baatonu est la langue du peuple Bariba, majoritaire dans le Borgou.\n2. Elle est notamment parlée à Parakou, Nikki et Kandi.\n3. Le Bénin compte une cinquantaine de langues nationales en plus du français.\n4. Chaque langue est associée à des traditions et des fêtes spécifiques, comme la Gaani.\n5. Le baatonu reste une langue vivante transmise au sein des familles.'
            },
            {
                "q": 'Quelle langue est parlée par le peuple Yoruba-Nagot du Sud-Est du Bénin, notamment autour de Porto-Novo et Kétou ?',
                "rep": ['yoruba', 'nagot'],
                "info": "1. Le yoruba est aussi parlé massivement au Nigeria voisin.\n2. Il est associé à une riche tradition orale, artistique et religieuse.\n3. Les masques Gelede sont notamment liés à cette aire culturelle.\n4. Le royaume historique de Kétou est l'un des foyers de cette culture au Bénin.\n5. Le yoruba influence fortement la culture du Sud-Est béninois."
            },
            {
                "q": 'Quelle langue est parlée par les Peul (Fulbé), éleveurs semi-nomades présents dans le Nord du Bénin ?',
                "rep": ['fulfulde', 'peul'],
                "info": "1. Le fulfulde est parlé par les communautés peules à travers toute l'Afrique de l'Ouest.\n2. Les Peul du Bénin sont traditionnellement liés à l'élevage transhumant.\n3. Leur mode de vie reste lié aux mouvements saisonniers du bétail.\n4. Cette langue est aussi parlée au Niger, au Mali et au Nigeria voisins.\n5. Elle véhicule une riche tradition orale et poétique."
            },
            {
                "q": 'Quelle pratique traditionnelle fon consiste parfois à organiser, parfois des années après un décès, une cérémonie complémentaire pour honorer pleinement le défunt ?',
                "rep": ['deuxieme funerailles', 'deuxièmes funérailles', 'sorties de deuil'],
                "info": "1. Ces cérémonies marquent symboliquement la libération définitive de l'âme du défunt.\n2. Elles peuvent rassembler de nombreux membres de la famille et de la communauté.\n3. Elles s'accompagnent souvent de chants, danses et offrandes.\n4. Cette pratique illustre l'importance du lien entre vivants et ancêtres dans la culture béninoise.\n5. Elle varie selon les ethnies et les régions du pays."
            },
            {
                "q": 'Quel artisanat décoratif, consistant à orner des calebasses séchées de motifs gravés ou peints, est pratiqué traditionnellement au Bénin ?',
                "rep": ['calebasses decorees', 'art de la calebasse', 'calebasses décorées'],
                "info": "1. Les calebasses servent à la fois d'objets utilitaires et décoratifs.\n2. Elles peuvent être gravées, peintes ou perlées selon les traditions locales.\n3. Elles sont parfois utilisées lors de cérémonies rituelles ou de fêtes.\n4. Cet artisanat se transmet souvent au sein des familles.\n5. Les calebasses décorées sont aussi vendues comme objets d'art touristique."
            },
            {
                "q": "Quel tissu, porté lors des fêtes et cérémonies au Bénin comme dans toute l'Afrique de l'Ouest, est communément appelé 'pagne' ?",
                "rep": ['pagne', 'pagne wax'],
                "info": "1. Le pagne wax est un tissu imprimé aux motifs colorés très populaire en Afrique de l'Ouest.\n2. Il est porté lors des mariages, baptêmes et grandes occasions au Bénin.\n3. Certains motifs de pagnes sont associés à des événements ou des messages particuliers.\n4. Le pagne est souvent assorti d'un foulard ou d'une coiffe.\n5. Il reste un marqueur fort de l'identité vestimentaire ouest-africaine."
            },
            {
                "q": "Quel art de la parole, transmis oralement par les griots ou les anciens, conserve l'histoire et la généalogie des familles royales au Bénin ?",
                "rep": ['tradition orale', 'griot'],
                "info": "1. La tradition orale a longtemps été le principal moyen de transmission de l'histoire au Bénin.\n2. Les griots ou conteurs jouent un rôle social et mémoriel important.\n3. Cette tradition a permis de conserver l'histoire des rois du Dahomey avant l'écriture.\n4. Elle reste vivante lors de cérémonies traditionnelles et familiales.\n5. Elle complète aujourd'hui les sources écrites pour les historiens du Bénin."
            },
            {
                "q": "Quelle divinité Vodoun, largement reconnue en Afrique de l'Ouest, est associée à la mer et aux eaux ?",
                "rep": ['mami wata'],
                "info": "1. Mami Wata est une divinité ou esprit des eaux vénéré dans plusieurs pays côtiers d'Afrique de l'Ouest.\n2. Elle est souvent représentée comme une figure mi-femme mi-poisson ou serpent.\n3. Son culte est particulièrement présent dans les villages côtiers et lagunaires du Bénin.\n4. Elle est associée à la fois à la beauté, à la richesse et au danger des eaux.\n5. Son culte s'est aussi répandu dans la diaspora africaine des Amériques."
            },
            {
                "q": 'Quelle divinité Vodoun majeure est associée à la terre, à la fertilité et aux maladies cutanées comme la variole ?',
                "rep": ['sakpata'],
                "info": "1. Sakpata est l'une des divinités les plus vénérées et redoutées du panthéon Vodoun fon.\n2. Il est traditionnellement associé à la terre et à certaines maladies.\n3. Des temples et autels lui sont dédiés dans plusieurs villages du Sud-Bénin.\n4. Son culte comporte des rituels spécifiques de protection et de guérison.\n5. Il illustre la complexité et la richesse du panthéon Vodoun béninois."
            },
            {
                "q": 'Quelle importance culturelle particulière est traditionnellement accordée aux naissances de jumeaux dans la culture yoruba-fon du Bénin ?',
                "rep": ['fete des jumeaux', 'culte des jumeaux', 'fête des jumeaux'],
                "info": '1. Les jumeaux occupent une place symbolique très particulière dans la culture yoruba et fon.\n2. Des rites et des fêtes spécifiques honorent leur naissance, considérée comme exceptionnelle.\n3. Des statuettes peuvent être conservées en hommage à un jumeau décédé.\n4. Cette tradition est aussi présente chez les Yoruba du Nigeria voisin.\n5. Elle illustre la richesse symbolique des croyances traditionnelles béninoises.'
            },
            {
                "q": 'Quel artisanat de tressage de fibres végétales en paniers, nattes ou chapeaux est pratiqué traditionnellement dans plusieurs régions du Bénin ?',
                "rep": ['vannerie'],
                "info": "1. La vannerie utilise des fibres végétales locales comme le rotin ou les feuilles de palmier.\n2. Elle permet de fabriquer des objets utilitaires comme des paniers ou des nattes.\n3. Cet artisanat se transmet souvent au sein des familles depuis l'enfance.\n4. Les objets en vannerie sont aussi vendus comme souvenirs artisanaux.\n5. Cette pratique reste vivante dans de nombreux villages béninois."
            },
            {
                "q": 'Quel instrument à percussion métallique, souvent utilisé pour rythmer les cérémonies Vodoun, ressemble à une cloche ou un gong ?',
                "rep": ['gong', 'clochette', 'gankogui'],
                "info": "1. Cet instrument métallique sert de guide rythmique dans de nombreuses cérémonies traditionnelles.\n2. Il accompagne souvent les tambours lors des danses rituelles.\n3. Sa sonorité aiguë et précise structure les rythmes complexes des musiques Vodoun.\n4. On le retrouve sous des formes similaires dans plusieurs pays d'Afrique de l'Ouest.\n5. Sa fabrication est un savoir-faire artisanal transmis localement."
            },
            {
                "q": 'Quelle pratique corporelle traditionnelle, consistant à marquer la peau pour indiquer une appartenance ethnique ou familiale, était autrefois répandue au Bénin ?',
                "rep": ['scarification'],
                "info": "1. La scarification servait traditionnellement à identifier l'origine ethnique ou familiale d'une personne.\n2. Elle pouvait aussi avoir une signification rituelle ou esthétique selon les régions.\n3. Cette pratique a beaucoup diminué avec la modernisation de la société béninoise.\n4. Elle reste étudiée comme un élément du patrimoine culturel immatériel du pays.\n5. Certaines marques restent visibles chez les générations plus âgées."
            },
            {
                "q": 'Quelle fête traditionnelle célèbre le début des récoltes de nouvelles ignames, notamment dans le Centre et le Nord du Bénin ?',
                "rep": ["fete de l'igname", "fête de l'igname"],
                "info": "1. Cette fête marque traditionnellement le début de la consommation des nouvelles récoltes.\n2. Elle s'accompagne souvent de cérémonies, de chants et de partages communautaires.\n3. L'igname occupe une place économique et symbolique importante au Bénin.\n4. Des rituels d'offrande aux ancêtres accompagnent parfois la fête.\n5. Des célébrations similaires existent dans plusieurs pays d'Afrique de l'Ouest."
            },
            {
                "q": "Quel artisanat de poterie, façonnant l'argile en récipients utilitaires ou rituels, est pratiqué traditionnellement dans plusieurs villages béninois ?",
                "rep": ['poterie'],
                "info": "1. La poterie traditionnelle est souvent réalisée à la main, sans tour de potier mécanique.\n2. Les récipients servent à la cuisine, au stockage de l'eau ou à des usages rituels.\n3. Cet artisanat se transmet généralement au sein des familles, souvent par les femmes.\n4. Certaines poteries sont utilisées dans des cérémonies Vodoun spécifiques.\n5. Cette pratique reste vivante dans plusieurs villages malgré la concurrence des objets industriels."
            },
        ]
    },
    "7": {
        "nom": "Politique",
        "icone": "🏛️",
        "color": "#F44336",
        "questions": [
            {
                "q": "Qui est devenu président du Bénin en mai 2026 ?",
                "rep": [
                    "romuald wadagni",
                    "wadagni"
                ],
                "info": "1. Ancien Ministre d'État des Finances.\n2. Élu pour un mandat de 7 ans.\n3. Connu pour sa rigueur budgétaire.\n4. Il a succédé à Patrice Talon.\n5. Premier président sous la nouvelle constitution.\n6. Investi le 24 mai 2026.\n7. Il mise sur la transformation numérique.\n8. Il jouit d'une forte réputation internationale.\n9. Sa gestion a attiré de nombreux investisseurs.\n10. Il incarne la continuité des réformes."
            },
            {
                "q": "Quelle institution constitutionnelle veille à la conformité des lois et des élections au Bénin ?",
                "rep": [
                    "cour constitutionnelle",
                    "la cour constitutionnelle"
                ],
                "info": "1. La Cour Constitutionnelle a été créée par la Constitution de 1990.\n2. Elle veille au respect de la légalité constitutionnelle.\n3. Elle valide les résultats des élections présidentielles et législatives.\n4. Elle peut être saisie par les citoyens pour des questions de droits fondamentaux.\n5. Elle joue un rôle clé dans la stabilité démocratique du pays."
            },
            {
                "q": "Quelle institution représente le pouvoir législatif au Bénin ?",
                "rep": [
                    "assemblee nationale",
                    "assemblée nationale",
                    "l'assemblee nationale"
                ],
                "info": "1. L'Assemblée Nationale siège à Porto-Novo.\n2. Les députés sont élus au suffrage universel direct.\n3. Elle vote les lois et contrôle l'action du gouvernement.\n4. Le nombre de sièges a évolué avec les réformes électorales récentes.\n5. Son président est une figure politique de premier plan."
            },
            {
                "q": "En quelle année la Constitution actuelle du Bénin a-t-elle été adoptée ?",
                "rep": [
                    "1990"
                ],
                "info": "1. La Constitution a été adoptée par référendum le 2 décembre 1990.\n2. Elle a instauré un régime présidentiel multipartite.\n3. Elle reste l'une des constitutions les plus stables d'Afrique de l'Ouest.\n4. Elle a été révisée en 2019 et en 2024 pour moderniser les institutions.\n5. Elle garantit la séparation des pouvoirs et les libertés fondamentales."
            },
            {
                "q": "Quelle grande réforme du système partisan, menée sous Talon, a réduit le nombre de partis politiques actifs ?",
                "rep": [
                    "charte des partis politiques",
                    "reforme du systeme partisan",
                    "réforme du système partisan"
                ],
                "info": "1. La nouvelle charte des partis a fixé des critères stricts de représentativité.\n2. Elle a entraîné une forte réduction du nombre de partis officiellement reconnus.\n3. Cette réforme a été controversée, jugée par certains trop restrictive.\n4. Elle visait, selon le gouvernement, à structurer le paysage politique.\n5. Elle a marqué les élections législatives de 2019 et 2023."
            },
            {
                "q": "Quel organe est chargé d'organiser les élections au Bénin ?",
                "rep": [
                    "cena",
                    "commission electorale nationale autonome",
                    "commission électorale nationale autonome"
                ],
                "info": "1. La CENA organise et supervise les élections nationales.\n2. Elle veille à la transparence et à la régularité du processus électoral.\n3. Elle travaille en lien avec la Cour Constitutionnelle pour la validation des résultats.\n4. Sa composition est régulièrement débattue lors des réformes électorales.\n5. Elle joue un rôle clé dans la crédibilité démocratique du pays."
            },
            {
                "q": "Quelle organisation régionale ouest-africaine, dont le Bénin est membre, œuvre pour l'intégration économique ?",
                "rep": [
                    "cedeao",
                    "la cedeao"
                ],
                "info": "1. La CEDEAO regroupe 15 pays d'Afrique de l'Ouest.\n2. Elle promeut la libre circulation des personnes et des biens.\n3. Le Bénin y est un membre actif depuis sa création en 1975.\n4. Elle intervient aussi dans la médiation des crises politiques régionales.\n5. Le passeport CEDEAO facilite les déplacements entre pays membres."
            },
            {
                "q": "Quelle réforme de 2019 a modifié en profondeur les modalités des élections législatives et communales couplées ?",
                "rep": [
                    "reforme electorale de 2019",
                    "réforme électorale de 2019"
                ],
                "info": "1. Les élections législatives et communales ont été couplées pour la première fois en 2019.\n2. Le scrutin a exigé un cautionnement élevé pour les partis candidats.\n3. Seuls deux partis proches du pouvoir avaient pu se présenter en 2019.\n4. Cette réforme a suscité un vif débat sur le pluralisme politique.\n5. Des ajustements ont suivi lors des scrutins suivants."
            },
            {
                "q": "Quel organe collégial transitoire a dirigé le Dahomey à plusieurs reprises dans les années 1960-70, regroupant plusieurs chefs d'État ?",
                "rep": [
                    "conseil presidentiel",
                    "conseil présidentiel"
                ],
                "info": "1. Le Conseil Présidentiel a réuni à tour de rôle plusieurs leaders politiques.\n2. Il visait à apaiser les rivalités régionales et politiques du jeune État.\n3. Cette période d'instabilité a précédé l'arrivée de Mathieu Kérékou en 1972.\n4. Le Dahomey a connu de nombreux coups d'État entre 1963 et 1972.\n5. Cette instabilité contraste avec la stabilité démocratique depuis 1990."
            },
            {
                "q": "Quelle institution est chargée de défendre les droits humains et de servir de médiateur entre l'État et les citoyens au Bénin ?",
                "rep": [
                    "mediateur de la republique",
                    "médiateur de la république"
                ],
                "info": "1. Le Médiateur de la République intervient dans les litiges entre administration et citoyens.\n2. Il peut aussi être saisi pour des questions de droits humains.\n3. Son rôle s'inscrit dans le renforcement de la bonne gouvernance.\n4. Il complète l'action de la Commission Béninoise des Droits de l'Homme.\n5. Cette institution illustre l'attachement du Bénin à l'État de droit."
            },
            {
                "q": "Quel mandat présidentiel, instauré par la révision constitutionnelle, dure désormais 7 ans non renouvelable ?",
                "rep": [
                    "mandat de 7 ans",
                    "septennat"
                ],
                "info": "1. La révision constitutionnelle de 2024 a instauré un mandat présidentiel de 7 ans.\n2. Ce mandat est non renouvelable, contrairement à l'ancien système de deux quinquennats.\n3. Romuald Wadagni est le premier président élu sous ce nouveau régime.\n4. Cette réforme s'accompagne de la création d'un poste de vice-président.\n5. Elle vise, selon ses promoteurs, à renforcer la stabilité institutionnelle."
            },
            {
                "q": "Quel nouveau poste a été créé lors des réformes constitutionnelles pour accompagner le président de la République ?",
                "rep": [
                    "vice-president",
                    "vice-président",
                    "poste de vice-president"
                ],
                "info": "1. Le poste de Vice-Président a été institué par la révision constitutionnelle.\n2. Le vice-président est élu sur le même ticket que le président.\n3. Il peut assurer l'intérim en cas d'empêchement du président.\n4. Cette réforme renforce la continuité de l'État en cas de vacance du pouvoir.\n5. C'est une innovation majeure dans l'histoire institutionnelle du Bénin."
            },
            {
                "q": "Comment se nomme le scrutin permettant aux citoyens béninois d'élire directement les maires de leur commune ?",
                "rep": [
                    "election municipale",
                    "élection communale",
                    "scrutin communal"
                ],
                "info": "1. Les élections communales permettent de choisir les conseillers municipaux.\n2. Ces conseillers élisent ensuite le maire de la commune.\n3. La décentralisation de 1999 a donné plus de pouvoir aux collectivités locales.\n4. Le Bénin compte 77 communes dotées d'un conseil municipal.\n5. Cette gouvernance locale rapproche les décisions des citoyens."
            },
            {
                "q": "Quel principe fondamental, inscrit dans la Constitution de 1990, limite historiquement le nombre de mandats présidentiels consécutifs ?",
                "rep": [
                    "limitation des mandats",
                    "deux mandats",
                    "limitation de mandat"
                ],
                "info": "1. La Constitution de 1990 limitait initialement le président à deux mandats de 5 ans.\n2. Ce principe a longtemps été présenté comme un rempart contre les dérives autoritaires.\n3. Plusieurs chefs d'État béninois ont respecté cette limite, renforçant la stabilité.\n4. La réforme de 2024 a remplacé ce système par un mandat unique de 7 ans.\n5. Le débat sur la limitation des mandats reste suivi de près dans la sous-région."
            },
            {
                "q": "Quelles sont les trois couleurs du drapeau national du Bénin, adopté en 1959 ?",
                "rep": [
                    "vert jaune rouge",
                    "vert, jaune et rouge"
                ],
                "info": "1. Le drapeau du Bénin associe le vert, le jaune et le rouge.\n2. Le vert symbolise l'espoir et la végétation.\n3. Le jaune représente les richesses culturelles du pays.\n4. Le rouge évoque le courage des ancêtres.\n5. Ce drapeau a été rétabli après la période du drapeau marxiste de 1975-1990."
            },
            {
                "q": "Quel sigle désigne l'union économique et monétaire régionale ouest-africaine dont le Bénin est membre ?",
                "rep": [
                    "uemoa"
                ],
                "info": "1. L'UEMOA regroupe huit pays d'Afrique de l'Ouest partageant le franc CFA.\n2. Elle favorise l'intégration économique et la libre circulation des biens.\n3. Son siège est basé à Ouagadougou, au Burkina Faso.\n4. Le Bénin y est membre fondateur depuis 1994.\n5. Elle coordonne les politiques économiques et monétaires régionales."
            },
            {
                "q": "Quel est le nom de l'hymne national du Bénin, adopté en 1960 ?",
                "rep": ["l'aube nouvelle", 'aube nouvelle'],
                "info": "1. L'hymne national 'L'Aube Nouvelle' est joué lors des cérémonies officielles.\n2. Il a été adopté dès l'indépendance du pays en 1960.\n3. Ses paroles évoquent la fierté et l'unité nationale.\n4. Il est enseigné aux élèves dans le cadre de l'éducation civique.\n5. Il reste inchangé malgré les évolutions politiques du pays depuis 1960."
            },
            {
                "q": 'Quelle est la devise nationale du Bénin, inscrite sur ses armoiries officielles ?',
                "rep": ['fraternite justice travail', 'fraternité justice travail'],
                "info": "1. Cette devise reflète les valeurs fondamentales affichées par l'État béninois.\n2. Elle figure sur les armoiries officielles du pays.\n3. Elle est reprise dans plusieurs documents et cérémonies officielles.\n4. Elle illustre les idéaux de cohésion sociale recherchés depuis l'indépendance.\n5. Elle accompagne le drapeau et l'hymne comme symbole national."
            },
            {
                "q": "Quel château fortifié, symbole de l'architecture traditionnelle Tata Somba, figure sur les armoiries du Bénin ?",
                "rep": ['chateau somba', 'tata somba', 'château somba'],
                "info": "1. Ce symbole représente l'architecture défensive typique du Nord-Ouest béninois.\n2. Il illustre la diversité culturelle et architecturale du pays.\n3. Les armoiries comportent aussi d'autres symboles comme un palmier et une étoile.\n4. Elles ont évolué dans leur forme depuis l'indépendance du pays.\n5. Elles accompagnent le drapeau dans la représentation officielle de l'État."
            },
            {
                "q": "Quelle institution est chargée de contrôler la gestion des finances publiques et de juger les comptes de l'État au Bénin ?",
                "rep": ['cour des comptes', 'chambre des comptes'],
                "info": "1. Cette institution veille à la bonne utilisation des deniers publics.\n2. Elle contrôle notamment l'exécution du budget de l'État.\n3. Son rôle s'est renforcé dans le cadre des réformes de gouvernance récentes.\n4. Elle complète le travail de l'Assemblée Nationale en matière de contrôle budgétaire.\n5. Elle contribue à la transparence de la gestion financière publique."
            },
            {
                "q": "Quelle est la plus haute juridiction de l'ordre judiciaire au Bénin, distincte de la Cour Constitutionnelle ?",
                "rep": ['cour supreme', 'cour suprême'],
                "info": "1. La Cour Suprême est la plus haute instance judiciaire, administrative et des comptes du pays.\n2. Elle se distingue de la Cour Constitutionnelle, chargée du contrôle de constitutionnalité.\n3. Elle joue un rôle essentiel dans l'application du droit et de la justice au Bénin.\n4. Ses décisions sont définitives dans l'ordre juridictionnel national.\n5. Elle contribue à la stabilité de l'État de droit béninois."
            },
            {
                "q": "Quelle institution est chargée de la défense des droits de l'homme et du contrôle du respect des libertés fondamentales au Bénin ?",
                "rep": ["commission beninoise des droits de l'homme", 'cbdh', "commission béninoise des droits de l'homme"],
                "info": "1. La CBDH veille au respect des droits fondamentaux des citoyens béninois.\n2. Elle peut être saisie en cas de violations présumées des droits humains.\n3. Elle complète le rôle du Médiateur de la République dans la protection des citoyens.\n4. Son action s'inscrit dans le cadre des engagements internationaux du Bénin.\n5. Elle contribue au dialogue entre la société civile et les institutions publiques."
            },
            {
                "q": "Quel jour de l'année est célébré comme fête nationale du Bénin, commémorant son indépendance en 1960 ?",
                "rep": ['1er aout', '1er août', 'le 1er aout'],
                "info": "1. Cette date commémore l'indépendance du Dahomey, devenu plus tard le Bénin.\n2. Elle est marquée par des cérémonies officielles à travers tout le pays.\n3. Le défilé militaire et les discours présidentiels en sont des moments forts.\n4. Elle rassemble symboliquement la nation autour de son histoire commune.\n5. Elle reste une date fondamentale du calendrier civique béninois."
            },
            {
                "q": 'Sur le drapeau du Bénin, quelle couleur occupe la bande verticale du côté de la hampe ?',
                "rep": ['vert', 'le vert'],
                "info": "1. Le drapeau du Bénin associe une bande verte verticale à deux bandes horizontales jaune et rouge.\n2. Le vert symbolise l'espoir et la végétation du pays.\n3. Ce drapeau a été rétabli après la période du drapeau marxiste de 1975 à 1990.\n4. Il reprend les couleurs traditionnellement associées au panafricanisme.\n5. Il est l'un des symboles forts de l'identité nationale béninoise."
            },
            {
                "q": "Quel mode de scrutin est utilisé pour élire les députés à l'Assemblée Nationale du Bénin ?",
                "rep": ['scrutin proportionnel', 'scrutin de liste a la proportionnelle', 'proportionnelle'],
                "info": "1. Les députés sont élus au scrutin de liste à la représentation proportionnelle.\n2. Ce mode de scrutin favorise une certaine diversité de représentation politique.\n3. Les élections se déroulent par circonscription départementale.\n4. Ce système a évolué au fil des réformes électorales successives.\n5. Il structure fortement la composition de l'Assemblée Nationale."
            },
            {
                "q": "Quelle est la durée du mandat des députés à l'Assemblée Nationale du Bénin ?",
                "rep": ['4 ans', 'quatre ans'],
                "info": '1. Les députés sont élus pour un mandat de quatre ans.\n2. Les élections législatives ont parfois été couplées aux élections communales.\n3. Ce mandat peut être renouvelé selon les résultats électoraux suivants.\n4. La durée du mandat parlementaire diffère de celle du mandat présidentiel.\n5. Elle structure le calendrier électoral national.'
            },
            {
                "q": 'À partir de quel âge un citoyen béninois peut-il voter aux élections nationales ?',
                "rep": ['18 ans'],
                "info": "1. La majorité électorale est fixée à 18 ans au Bénin.\n2. Tout citoyen majeur disposant d'une carte d'électeur peut voter.\n3. L'inscription sur les listes électorales est une étape préalable obligatoire.\n4. Ce seuil est conforme aux standards démocratiques internationaux.\n5. Il s'applique à l'ensemble des élections nationales et locales."
            },
            {
                "q": 'Quelle organisation panafricaine, dont le siège est à Addis-Abeba, regroupe le Bénin avec les autres pays du continent ?',
                "rep": ['union africaine', 'ua'],
                "info": "1. L'Union Africaine a succédé à l'Organisation de l'Unité Africaine (OUA) en 2002.\n2. Elle œuvre pour l'intégration politique et économique du continent africain.\n3. Le Bénin participe activement à ses sommets et initiatives diplomatiques.\n4. Boni Yayi a présidé l'Union Africaine en 2012, durant sa présidence du Bénin.\n5. Elle intervient aussi dans la médiation des crises politiques sur le continent."
            },
            {
                "q": 'Depuis quelle année la décentralisation, donnant davantage de pouvoir aux communes, est-elle effective au Bénin ?',
                "rep": ['1999'],
                "info": "1. La réforme de la décentralisation a créé 77 communes dotées d'un conseil municipal élu.\n2. Elle visait à rapprocher la prise de décision des citoyens.\n3. Les premières élections communales ont eu lieu au début des années 2000.\n4. Cette réforme a profondément transformé la gouvernance locale béninoise.\n5. Elle complète les réformes démocratiques amorcées en 1990."
            },
            {
                "q": 'Quel statut administratif particulier est attribué à certaines grandes villes comme Cotonou, Porto-Novo et Parakou, en raison de leur poids démographique ?',
                "rep": ['statut particulier', 'ville a statut particulier', 'ville à statut particulier'],
                "info": "1. Ce statut tient compte de leur importance démographique et économique spécifique.\n2. Il peut influencer l'organisation administrative et politique de ces communes.\n3. Ces villes concentrent une grande partie de l'activité économique nationale.\n4. Leur gestion représente un enjeu majeur pour les politiques urbaines du pays.\n5. Ce statut illustre les défis particuliers de l'urbanisation rapide au Bénin."
            },
            {
                "q": 'Quelle organisation internationale regroupant les pays ayant le français en commun le Bénin a-t-il rejoint, et dont il a accueilli un sommet à Cotonou en 1995 ?',
                "rep": ['organisation internationale de la francophonie', 'oif', 'francophonie'],
                "info": "1. Le Bénin est membre actif de la Francophonie depuis sa création.\n2. Il a accueilli un sommet de la Francophonie à Cotonou en 1995.\n3. Cette organisation favorise la coopération culturelle, économique et politique entre pays francophones.\n4. Le Bénin est souvent cité pour son riche héritage éducatif francophone en Afrique de l'Ouest.\n5. Cette adhésion renforce ses liens diplomatiques avec de nombreux pays du monde."
            },
        ]
    },
    "8": {
        "nom": "Cuisine",
        "icone": "🍲",
        "color": "#8BC34A",
        "questions": [
            {
                "q": "Comment appelle-t-on le fromage traditionnel peul du Bénin ?",
                "rep": [
                    "wagashi",
                    "le wagashi"
                ],
                "info": "1. Fabriqué à partir de lait de vache.\n2. La sève de calotropis procera sert de coagulant.\n3. Il est souvent coloré en rouge avec des tiges de sorgho.\n4. Originaire des communautés Peules du Nord.\n5. Il peut être frit ou cuisiné en sauce.\n6. Riche en protéines.\n7. C'est un cadeau très prisé des voyageurs.\n8. Sa texture ressemble à la mozzarella.\n9. On le trouve sur tous les marchés.\n10. Symbole culinaire du Nord Bénin."
            },
            {
                "q": "Quelle pâte fermentée à base de maïs, souvent servie avec une sauce tomate pimentée, est un plat emblématique du Sud ?",
                "rep": [
                    "pate rouge",
                    "pâte rouge"
                ],
                "info": "1. La pâte rouge est faite à base de farine de maïs fermentée.\n2. Elle est généralement accompagnée d'une sauce tomate épicée.\n3. On y ajoute souvent du poisson fumé ou de la viande.\n4. C'est un plat consommé quotidiennement dans le Sud du Bénin.\n5. Sa préparation demande un savoir-faire transmis de génération en génération."
            },
            {
                "q": "Quel plat à base de farine de maïs, cuit puis pilé, est servi avec différentes sauces et est très consommé au Bénin ?",
                "rep": [
                    "akassa",
                    "l'akassa"
                ],
                "info": "1. L'akassa est obtenu à partir de pâte de maïs fermentée et cuite.\n2. Il se consomme avec des sauces variées, comme la sauce tomate ou arachide.\n3. C'est l'équivalent béninois du 'eba' ou du 'fufu' dans d'autres pays.\n4. Il est souvent vendu emballé dans des feuilles fraîches sur les marchés.\n5. C'est un aliment de base très répandu dans tout le pays."
            },
            {
                "q": "Quel petit gâteau de riz cuit à la vapeur, souvent vendu enveloppé dans des feuilles, est populaire au Bénin ?",
                "rep": [
                    "ablo",
                    "l'ablo"
                ],
                "info": "1. L'ablo est préparé à partir de pâte de riz fermentée.\n2. Il est cuit à la vapeur, souvent dans des feuilles de bananier.\n3. Il se déguste généralement avec une sauce pimentée ou du poisson grillé.\n4. C'est une spécialité très populaire le long du littoral.\n5. Il est aussi consommé au Togo voisin sous le même nom."
            },
            {
                "q": "Quelle boisson alcoolisée traditionnelle est distillée à partir de vin de palme dans le Sud du Bénin ?",
                "rep": [
                    "sodabi",
                    "le sodabi"
                ],
                "info": "1. Le sodabi est obtenu par distillation du vin de palme.\n2. Son nom viendrait de celui d'un pionnier de sa distillation.\n3. Il est très présent lors des cérémonies traditionnelles et festives.\n4. Il est parfois parfumé avec des écorces ou des épices locales.\n5. C'est l'une des boissons spiritueuses les plus emblématiques du pays."
            },
            {
                "q": "Comment appelle-t-on le riz traditionnel cuit avec des haricots, plat populaire et économique au Bénin ?",
                "rep": [
                    "atassi",
                    "riz et haricots",
                    "riz-niebe"
                ],
                "info": "1. L'atassi associe riz et haricots cuits ensemble ou en accompagnement.\n2. C'est un plat nourrissant, riche en protéines végétales.\n3. Il est souvent servi avec une sauce tomate ou une sauce gboma.\n4. C'est un repas courant pour les familles béninoises au quotidien.\n5. Il se retrouve sous des formes similaires dans toute l'Afrique de l'Ouest."
            },
            {
                "q": "Quelle boisson fermentée à base de sorgho est traditionnellement consommée dans le Nord du Bénin ?",
                "rep": [
                    "tchakpalo",
                    "le tchakpalo",
                    "tchoukoutou"
                ],
                "info": "1. Le tchakpalo (ou tchoukoutou) est une bière artisanale à base de sorgho.\n2. Elle est légèrement alcoolisée et consommée lors des fêtes communautaires.\n3. Sa préparation est souvent assurée par les femmes du village.\n4. Elle est servie dans des calebasses traditionnelles.\n5. Elle occupe une place importante dans la convivialité du Nord-Bénin."
            },
            {
                "q": "Quel beignet sucré à base de farine de blé ou de maïs est un snack de rue très populaire au Bénin ?",
                "rep": [
                    "yovo doko",
                    "beignet"
                ],
                "info": "1. Le 'yovo doko' signifie littéralement 'pain du Blanc' en langue locale.\n2. Ce beignet est frit et souvent vendu chaud le matin dans les rues.\n3. Il est apprécié pour le petit-déjeuner avec du café ou du bouillie.\n4. Sa préparation simple en fait un commerce de rue très courant.\n5. Il existe aussi des versions sucrées avec de la banane."
            },
            {
                "q": "Quelle sauce verte, à base de feuilles d'épinard local, accompagne souvent la pâte ou l'akassa au Bénin ?",
                "rep": [
                    "sauce gboma",
                    "gboma",
                    "sauce feuilles"
                ],
                "info": "1. La sauce gboma est préparée avec des feuilles d'épinard africain.\n2. Elle est souvent enrichie de viande, de poisson fumé ou de crevettes.\n3. Elle accompagne fréquemment la pâte rouge ou l'akassa.\n4. Elle est appréciée pour sa richesse nutritionnelle.\n5. Chaque famille a souvent sa propre recette de préparation."
            },
            {
                "q": "Comment appelle-t-on l'igname écrasée et pilée, souvent servie avec une sauce à base d'arachide ou de tomate ?",
                "rep": [
                    "igname pilee",
                    "igname pilée"
                ],
                "info": "1. L'igname pilée est obtenue après cuisson puis pilonnage de l'igname.\n2. Elle est très consommée dans le Centre et le Nord du Bénin.\n3. Elle accompagne souvent une sauce arachide ou une sauce tomate épicée.\n4. Sa préparation demande un effort physique, traditionnellement fait au pilon.\n5. Elle est aussi très populaire dans les régions voisines comme le Nigeria."
            },
            {
                "q": "Quelle collation croustillante à base d'arachide pilée et frite est un snack traditionnel très apprécié au Bénin ?",
                "rep": [
                    "kluiklui",
                    "kluikui"
                ],
                "info": "1. Le kluiklui est fabriqué à partir de pâte d'arachide pressée et frite.\n2. Il se présente sous forme de petits beignets croustillants en forme de couronne.\n3. C'est un snack très populaire vendu sur les marchés et dans les rues.\n4. Il est riche en protéines et apprécié pour son goût salé et croquant.\n5. Il accompagne souvent une boisson sucrée ou se mange seul."
            },
            {
                "q": "Quel poisson fumé est très utilisé pour parfumer les sauces traditionnelles béninoises ?",
                "rep": [
                    "poisson fume",
                    "poisson fumé"
                ],
                "info": "1. Le poisson fumé est une technique de conservation très répandue dans les régions lagunaires.\n2. Il apporte une saveur distinctive aux sauces comme la sauce gboma ou la sauce tomate.\n3. La pêche et le fumage du poisson sont des activités économiques importantes au Sud.\n4. Les marchés de Cotonou et de Ganvié en proposent une large variété.\n5. Il est aussi exporté vers les pays voisins."
            },
            {
                "q": "Quelle sauce à base d'arachide pilée accompagne traditionnellement la pâte ou le riz au Bénin ?",
                "rep": [
                    "sauce arachide",
                    "sauce d'arachide"
                ],
                "info": "1. La sauce arachide est préparée à partir de pâte d'arachide cuite avec des épices.\n2. Elle peut être enrichie de viande, de poisson ou de légumes.\n3. C'est l'une des sauces les plus répandues dans toute l'Afrique de l'Ouest.\n4. Elle accompagne aussi bien le riz que l'igname pilée ou la pâte.\n5. Sa préparation varie légèrement selon les régions du Bénin."
            },
            {
                "q": "Quel mets à base de crabes, typique des zones côtières et lagunaires, est très apprécié à Cotonou ?",
                "rep": [
                    "sauce crabe",
                    "crabe"
                ],
                "info": "1. La sauce crabe est préparée avec les crabes pêchés dans les lagunes côtières.\n2. Elle est souvent relevée avec du piment et des épices locales.\n3. C'est un plat festif apprécié notamment lors des grandes occasions.\n4. Les zones de Ganvié et de Cotonou en sont particulièrement réputées.\n5. Elle illustre la richesse des produits issus des écosystèmes lagunaires."
            },
            {
                "q": "Quel jus de fruit local sucré, fabriqué à partir d'un fruit tropical réputé, est très consommé au Bénin ?",
                "rep": [
                    "jus d'ananas",
                    "jus d'ananas d'allada"
                ],
                "info": "1. Le jus d'ananas est fabriqué à partir des fameux ananas d'Allada.\n2. Il est vendu frais sur les marchés ou en bouteille dans le commerce.\n3. C'est une boisson rafraîchissante très populaire, surtout en saison chaude.\n4. Sa production soutient l'économie locale des producteurs d'ananas.\n5. Il témoigne de la richesse fruitière du Sud-Bénin."
            },
            {
                "q": "Quelle boisson chaude à base de bouillie de céréales est traditionnellement consommée au petit-déjeuner au Bénin ?",
                "rep": [
                    "bouillie",
                    "bouillie de mais",
                    "bouillie de mil"
                ],
                "info": "1. La bouillie est préparée à base de farine de maïs ou de mil.\n2. Elle est souvent sucrée et parfumée au gingembre ou à la vanille.\n3. C'est un petit-déjeuner traditionnel répandu dans tout le pays.\n4. Elle est parfois accompagnée de beignets comme le yovo doko.\n5. Elle reste très appréciée des enfants comme des adultes."
            },
            {
                "q": 'Quelle boisson ou dessert à base de maïs fermenté, légèrement acidulé et sucré, est consommé frais au Bénin ?',
                "rep": ['akpan'],
                "info": "1. L'akpan est apprécié comme dessert ou collation rafraîchissante.\n2. Il est préparé à partir de maïs fermenté puis sucré.\n3. Sa texture est proche d'une bouillie ou d'un pudding léger.\n4. Il est très populaire pendant les périodes chaudes.\n5. Il se vend fréquemment sur les marchés et dans la rue."
            },
            {
                "q": "Quel plat de fête à base de riz, souvent préparé avec de la viande, des légumes et beaucoup d'épices, est servi lors des grandes occasions au Bénin ?",
                "rep": ['riz gras'],
                "info": "1. Le riz gras est un plat copieux préparé pour les mariages, baptêmes et fêtes familiales.\n2. Il associe souvent viande, légumes et une sauce riche en épices.\n3. Sa préparation demande du temps et un savoir-faire culinaire particulier.\n4. Il se retrouve sous des formes similaires dans plusieurs pays d'Afrique de l'Ouest.\n5. C'est un plat convivial souvent partagé en grande quantité."
            },
            {
                "q": "Quelle boisson sucrée et acidulée, à base de fleurs séchées d'hibiscus, est très populaire et rafraîchissante au Bénin ?",
                "rep": ['bissap'],
                "info": "1. Le bissap est préparé à partir de fleurs séchées d'hibiscus (oseille de Guinée).\n2. Il est souvent sucré et parfumé avec de la menthe ou du gingembre.\n3. C'est une boisson très répandue dans toute l'Afrique de l'Ouest.\n4. Il est apprécié pour son goût acidulé et sa couleur rouge caractéristique.\n5. Il se consomme frais, particulièrement pendant la saison chaude."
            },
            {
                "q": 'Quelle boisson piquante et rafraîchissante, à base de racine de gingembre frais, est très appréciée au Bénin ?',
                "rep": ['jus de gingembre'],
                "info": '1. Le jus de gingembre est préparé à partir de racines fraîches râpées et infusées.\n2. Il est souvent sucré et parfois parfumé à la menthe ou au citron.\n3. Sa saveur piquante en fait une boisson rafraîchissante très prisée.\n4. Il est vendu frais sur les marchés et lors des évènements festifs.\n5. Il est aussi apprécié pour ses vertus digestives traditionnelles.'
            },
            {
                "q": "Quel condiment fermenté à base de graines de néré, très utilisé pour relever les sauces traditionnelles béninoises, porte le nom local d'afitin ?",
                "rep": ['afitin', 'iru'],
                "info": "1. L'afitin est obtenu par fermentation des graines de néré.\n2. Il donne une saveur forte et caractéristique aux sauces traditionnelles.\n3. Ce condiment est très répandu dans la cuisine ouest-africaine.\n4. Sa préparation demande plusieurs jours de fermentation contrôlée.\n5. Il est souvent utilisé en complément du poisson fumé dans les sauces."
            },
            {
                "q": 'Quel dessert ou accompagnement à base de banane plantain frite est couramment servi au Bénin ?',
                "rep": ['banane plantain frite', 'banane frite'],
                "info": "1. La banane plantain frite peut être servie sucrée ou salée selon les recettes.\n2. Elle accompagne souvent des plats de poisson ou de viande grillée.\n3. C'est un mets très répandu dans toute l'Afrique de l'Ouest.\n4. Sa préparation simple en fait un plat de rue très populaire.\n5. Elle peut aussi être préparée en purée ou en chips."
            },
            {
                "q": "Quelle boisson naturellement fermentée, récoltée directement de la sève du palmier sans distillation, est à l'origine du sodabi une fois distillée ?",
                "rep": ['vin de palme'],
                "info": '1. Le vin de palme est obtenu directement de la sève des palmiers récoltée et laissée fermenter.\n2. Il est consommé tel quel ou distillé pour produire le sodabi.\n3. Sa récolte traditionnelle se fait souvent au lever du jour.\n4. Il occupe une place importante dans plusieurs cérémonies traditionnelles.\n5. Il illustre le lien étroit entre la culture du palmier et les traditions béninoises.'
            },
            {
                "q": 'Quel petit beignet frit à base de farine de haricot niébé, populaire comme snack de rue au Bénin et dans la sous-région, est parfois appelé akara ?',
                "rep": ['beignets de haricot', 'akara'],
                "info": "1. Ce beignet est préparé à partir de pâte de haricot niébé moulue et épicée.\n2. Il est frit dans l'huile chaude jusqu'à devenir doré et croustillant.\n3. Il est très populaire comme snack de rue, notamment le matin.\n4. Cette préparation se retrouve sous des noms similaires au Nigeria et au Togo.\n5. Il est souvent accompagné d'une sauce pimentée."
            },
            {
                "q": "Quelle préparation à base de farine de céréale, cuite puis refroidie en boule compacte, accompagne les sauces dans le Nord du Bénin et porte le nom de 'tô' ?",
                "rep": ['to', 'tô'],
                "info": "1. Le tô est préparé à partir de farine de maïs, de mil ou de sorgho.\n2. Il est très consommé dans le Nord du Bénin et dans la zone sahélienne.\n3. Il se mange généralement avec une sauce relevée, parfois à base de gombo.\n4. Sa préparation demande un brassage long et énergique de la pâte.\n5. C'est un plat de base essentiel à l'alimentation quotidienne du Nord."
            },
            {
                "q": "Quel fruit tropical à la chair orange et sucrée, riche en vitamine A, est aussi cultivé au Bénin en complément de l'ananas ?",
                "rep": ['mangue'],
                "info": '1. La mangue est cultivée dans plusieurs régions du Bénin, notamment au Nord.\n2. Elle est consommée fraîche, séchée ou transformée en jus.\n3. Sa récolte donne lieu à une activité économique saisonnière importante.\n4. Le Bénin exporte une partie de sa production de mangues séchées.\n5. Elle complète la diversité des fruits tropicaux cultivés dans le pays.'
            },
            {
                "q": 'Quel condiment pimenté, à base de piment frais écrasé, accompagne presque systématiquement les plats traditionnels béninois ?',
                "rep": ['piment', 'sauce piment'],
                "info": "1. Le piment est un ingrédient incontournable de la cuisine béninoise.\n2. Il est souvent préparé frais, écrasé avec de l'oignon et parfois de la tomate.\n3. Son intensité varie selon les variétés utilisées localement.\n4. Il accompagne aussi bien les sauces que les grillades.\n5. Sa présence est quasi systématique sur les tables béninoises."
            },
            {
                "q": 'Quel fruit à coque, riche en matières grasses, est consommé grillé en collation et sert aussi à fabriquer le kluiklui au Bénin ?',
                "rep": ['arachide'],
                "info": "1. L'arachide est cultivée dans plusieurs régions du Bénin.\n2. Elle est consommée grillée, en pâte ou transformée en huile.\n3. Elle sert de base à la préparation du kluiklui, snack croustillant traditionnel.\n4. Elle entre aussi dans la composition de plusieurs sauces béninoises.\n5. C'est une culture importante pour la sécurité alimentaire et les revenus agricoles."
            },
            {
                "q": 'Quel mets à base de viande grillée et épicée, très populaire dans la restauration de rue béninoise, est souvent consommé le soir ?',
                "rep": ['viande grillee', 'brochettes', 'viande grillée'],
                "info": "1. La viande grillée est un classique de la restauration de rue au Bénin, notamment le soir.\n2. Elle est souvent accompagnée de piment, d'oignon et parfois de moutarde locale.\n3. Les grillades sont très populaires lors des sorties entre amis.\n4. Le mouton, le bœuf et le poulet sont les viandes les plus utilisées.\n5. C'est un mets convivial souvent partagé en groupe."
            },
            {
                "q": 'Quelle sauce à base de tomate fraîche, oignon et piment sert de base à de nombreux plats traditionnels comme la pâte ou le riz au Bénin ?',
                "rep": ['sauce tomate'],
                "info": "1. La sauce tomate est l'une des bases les plus utilisées de la cuisine béninoise.\n2. Elle peut être enrichie de poisson, de viande ou de légumes selon les recettes.\n3. Elle accompagne aussi bien la pâte rouge que le riz ou l'igname pilée.\n4. Sa préparation varie légèrement d'une région à l'autre.\n5. C'est une base essentielle de nombreuses recettes familiales béninoises."
            },
            {
                "q": 'Quel dessert ou friandise sucrée, à base de noix de coco râpée et de sucre, est vendu par les marchandes ambulantes au Bénin ?',
                "rep": ['coco sucre', 'noix de coco sucree', 'coco sucré'],
                "info": "1. Cette friandise est préparée à partir de noix de coco fraîche râpée et cuite avec du sucre.\n2. Elle est vendue en petites portions par les marchandes ambulantes.\n3. C'est une douceur très appréciée des enfants comme des adultes.\n4. Sa préparation simple en fait un commerce de rue accessible.\n5. Elle illustre la richesse des desserts traditionnels à base de produits locaux."
            },
        ]
    },
    "9": {
        "nom": "Arts & Cinéma",
        "icone": "🎨",
        "color": "#E91E63",
        "questions": [
            {
                "q": "Quelle chanteuse béninoise mondialement connue a remporté plusieurs Grammy Awards ?",
                "rep": [
                    "angelique kidjo",
                    "angélique kidjo"
                ],
                "info": "1. Angélique Kidjo est née à Ouidah en 1960.\n2. Elle est l'une des artistes africaines les plus récompensées au monde.\n3. Elle chante en fon, en yoruba, en français et en anglais.\n4. Elle est ambassadrice de l'UNICEF pour l'éducation des filles.\n5. Elle a réinterprété des albums entiers comme 'Remain in Light' de Talking Heads."
            },
            {
                "q": "Quel artiste plasticien béninois utilise des bidons d'essence recyclés pour créer des masques contemporains ?",
                "rep": [
                    "romuald hazoume",
                    "romuald hazoumè"
                ],
                "info": "1. Romuald Hazoumè transforme des objets du quotidien en œuvres engagées.\n2. Ses masques en bidons dénoncent la contrebande de carburant et la société de consommation.\n3. Il a exposé à la Biennale de Venise et dans de grands musées internationaux.\n4. Son travail mêle tradition des masques africains et critique sociale moderne.\n5. Il est l'un des artistes contemporains africains les plus reconnus."
            },
            {
                "q": "Quel musée privé d'art contemporain africain, basé à Ouidah, propose des expositions gratuites au grand public ?",
                "rep": [
                    "fondation zinsou",
                    "musee zinsou"
                ],
                "info": "1. La Fondation Zinsou a été créée en 2005 par Marie-Cécile Zinsou.\n2. Elle a permis à des milliers de Béninois de découvrir l'art contemporain gratuitement.\n3. Son musée de Ouidah occupe une ancienne demeure coloniale restaurée.\n4. Elle soutient aussi la formation de jeunes artistes africains.\n5. Elle organise régulièrement des expositions itinérantes dans le pays."
            },
            {
                "q": "Quel réalisateur béninois est connu pour ses comédies populaires et son franc-parler dans le cinéma africain ?",
                "rep": [
                    "jean odoutan"
                ],
                "info": "1. Jean Odoutan est un cinéaste, scénariste et acteur béninois.\n2. Il a fondé le festival de cinéma 'Quintessence' à Ouidah.\n3. Ses films mêlent souvent humour et critique sociale.\n4. Il a réalisé plusieurs longs-métrages présentés dans des festivals internationaux.\n5. Il défend un cinéma africain populaire, accessible et indépendant."
            },
            {
                "q": "Quel art traditionnel de tissus brodés, originaire d'Abomey, raconte en images l'histoire des rois du Dahomey ?",
                "rep": [
                    "tenture appliquee d'abomey",
                    "tenture appliquée"
                ],
                "info": "1. Ces tentures sont fabriquées par des ateliers familiaux transmis de génération en génération.\n2. Chaque motif représente un symbole ou un exploit royal.\n3. Elles étaient à l'origine réservées à la décoration des palais royaux.\n4. Elles sont aujourd'hui vendues comme œuvres d'art à travers le monde.\n5. Elles constituent une véritable bande dessinée historique du royaume du Dahomey."
            },
            {
                "q": "Quel art de la sculpture en bronze, pratiqué traditionnellement à la cour d'Abomey, illustre les symboles royaux ?",
                "rep": [
                    "bronze d'abomey",
                    "fonderie royale d'abomey"
                ],
                "info": "1. Les bronziers royaux fabriquaient des statuettes représentant les emblèmes de chaque roi.\n2. Cette tradition artisanale se perpétue encore aujourd'hui à Abomey.\n3. Les œuvres sont très recherchées par les amateurs d'art africain.\n4. Elles témoignent d'une grande maîtrise technique du métal.\n5. Elles sont exposées dans plusieurs musées au Bénin et à l'étranger."
            },
            {
                "q": "Quel film international à succès s'est inspiré des guerrières Agojié du royaume du Dahomey ?",
                "rep": [
                    "the woman king"
                ],
                "info": "1. Le film 'The Woman King' (2022) met en scène les Amazones du Dahomey.\n2. Il a contribué à faire connaître l'histoire des Agojié au grand public mondial.\n3. Le film a suscité un débat sur la fidélité historique de certains éléments du récit.\n4. Il a néanmoins renforcé l'intérêt international pour le patrimoine béninois.\n5. Plusieurs historiens béninois ont été consultés pour le film."
            },
            {
                "q": "Quelle forme d'art vivant, mêlant masques sculptés et danse, est reconnue par l'UNESCO comme patrimoine immatériel ?",
                "rep": [
                    "gelede",
                    "masques gelede"
                ],
                "info": "1. Les performances Gelede combinent sculpture, danse, musique et satire sociale.\n2. Elles rendent hommage au pouvoir spirituel des femmes âgées.\n3. L'UNESCO les a inscrites sur la liste du patrimoine immatériel en 2008.\n4. Cette tradition est partagée entre Bénin, Nigeria et Togo.\n5. Les masques eux-mêmes sont de véritables œuvres sculpturales."
            },
            {
                "q": "Quel festival de cinéma, créé par un réalisateur béninois, se tient régulièrement à Ouidah ?",
                "rep": [
                    "quintessence",
                    "festival quintessence"
                ],
                "info": "1. Le festival Quintessence a été fondé par le cinéaste Jean Odoutan.\n2. Il vise à promouvoir le cinéma africain et international à Ouidah.\n3. Il propose des projections gratuites en plein air pour la population locale.\n4. Il accueille des réalisateurs et acteurs venus de plusieurs pays.\n5. Il contribue au développement culturel de la ville historique de Ouidah."
            },
            {
                "q": "Quel art de la peinture sous verre, hérité d'influences mystiques, est pratiqué par certains artistes béninois contemporains ?",
                "rep": [
                    "peinture sous verre"
                ],
                "info": "1. La peinture sous verre représente souvent des scènes religieuses ou Vodoun.\n2. Cette technique consiste à peindre à l'envers sur une plaque de verre transparente.\n3. Elle s'inspire parfois d'influences venues d'Afrique du Nord et d'Asie.\n4. Plusieurs artistes béninois contemporains la pratiquent encore aujourd'hui.\n5. Ces œuvres sont prisées par les collectionneurs d'art populaire africain."
            },
            {
                "q": "Quelle institution culturelle nationale conserve et expose les bas-reliefs et trésors royaux du royaume du Dahomey ?",
                "rep": [
                    "musee historique d'abomey",
                    "musée historique d'abomey"
                ],
                "info": "1. Le musée historique d'Abomey occupe une partie des anciens palais royaux.\n2. Il conserve trônes, armes, bas-reliefs et objets rituels royaux.\n3. Le site est classé au patrimoine mondial de l'UNESCO depuis 1985.\n4. Il constitue une référence majeure pour l'histoire du Dahomey.\n5. Il attire chercheurs, étudiants et touristes du monde entier."
            },
            {
                "q": "Quel art populaire de la 'récade', bâton sculpté symbolique, servait à transmettre les messages des rois du Dahomey ?",
                "rep": [
                    "recade",
                    "récade",
                    "la recade royale"
                ],
                "info": "1. Les récades étaient des bâtons sculptés portant des symboles royaux.\n2. Elles servaient de sceau ou de message officiel transmis au nom du roi.\n3. Chaque sculpture représentait souvent un proverbe ou un exploit du souverain.\n4. Elles étaient confiées à des messagers de confiance du palais.\n5. Elles sont aujourd'hui exposées comme objets d'art historique précieux."
            },
            {
                "q": "Quel grand centre culturel de Cotonou accueille concerts, expositions et spectacles contemporains béninois ?",
                "rep": [
                    "institut francais",
                    "centre culturel",
                    "institut français"
                ],
                "info": "1. Plusieurs centres culturels à Cotonou soutiennent la création artistique locale.\n2. Ils accueillent concerts, expositions, projections et ateliers.\n3. Ils permettent aux jeunes artistes béninois de se faire connaître.\n4. Des collaborations internationales y sont régulièrement organisées.\n5. Ils participent activement au rayonnement culturel du Bénin."
            },
            {
                "q": "Quel art musical traditionnel, mêlant tambours et chants, accompagne encore aujourd'hui les cérémonies royales d'Abomey ?",
                "rep": [
                    "musique royale d'abomey",
                    "tambours royaux"
                ],
                "info": "1. Les cérémonies royales d'Abomey conservent encore des rythmes et chants ancestraux.\n2. Certains tambours sont réservés exclusivement aux cérémonies de la cour.\n3. Ces traditions musicales accompagnent les commémorations historiques annuelles.\n4. Elles constituent un patrimoine vivant transmis depuis des siècles.\n5. Elles attirent l'attention de chercheurs en ethnomusicologie du monde entier."
            },
            {
                "q": "Quel mouvement artistique contemporain met en avant la nouvelle génération de plasticiens et photographes béninois ?",
                "rep": [
                    "art contemporain beninois",
                    "art contemporain béninois"
                ],
                "info": "1. Une nouvelle génération d'artistes béninois investit la photographie, la sculpture et l'installation.\n2. Des galeries et fondations comme Zinsou soutiennent leur émergence.\n3. Ces artistes exposent de plus en plus à l'international.\n4. Ils interrogent souvent l'histoire, l'identité et la modernité du pays.\n5. Cotonou s'affirme progressivement comme une scène artistique dynamique en Afrique de l'Ouest."
            },
            {
                "q": "Quel peintre et sculpteur béninois a participé à la restauration des bas-reliefs des palais royaux d'Abomey et exposé au Centre Pompidou à Paris ?",
                "rep": ['cyprien tokoudagba'],
                "info": "1. Cyprien Tokoudagba est reconnu pour son travail sur le patrimoine royal d'Abomey.\n2. Il a contribué à la restauration des bas-reliefs historiques classés à l'UNESCO.\n3. Son œuvre personnelle s'inspire fortement de l'iconographie Vodoun et royale.\n4. Il a exposé dans de grandes institutions internationales comme le Centre Pompidou.\n5. Son travail a contribué à faire connaître l'art béninois à l'international."
            },
            {
                "q": "Quelle forme d'expression artistique urbaine, mêlant messages sociaux et esthétique moderne, se développe de plus en plus sur les murs de Cotonou ?",
                "rep": ['street art', 'graffiti'],
                "info": "1. Le street art permet à de jeunes artistes béninois de s'exprimer sur des thèmes sociaux.\n2. Il transforme certains murs de Cotonou en véritables œuvres visuelles.\n3. Cette forme d'art touche un public large, hors des galeries traditionnelles.\n4. Elle s'inscrit dans une dynamique artistique urbaine en pleine expansion en Afrique de l'Ouest.\n5. Certains projets associent street art et sensibilisation citoyenne."
            },
            {
                "q": 'Quelle technique artisanale de teinture, consistant à nouer ou cirer le tissu avant de le plonger dans un bain de couleur, est pratiquée au Bénin pour fabriquer des pagnes uniques ?',
                "rep": ['teinture batik', 'tie and dye', 'batik'],
                "info": "1. Cette technique permet de créer des motifs uniques sur chaque pièce de tissu.\n2. Elle combine savoir-faire artisanal et créativité esthétique.\n3. Les pagnes ainsi obtenus sont très appréciés pour leur originalité.\n4. Cet artisanat est pratiqué dans plusieurs ateliers au Bénin.\n5. Il s'inscrit dans la riche tradition textile ouest-africaine."
            },
            {
                "q": 'Quel grand festival panafricain de cinéma, basé à Ouagadougou, voit régulièrement la participation de réalisateurs béninois ?',
                "rep": ['fespaco'],
                "info": "1. Le FESPACO est l'un des plus importants festivals de cinéma africain.\n2. Des réalisateurs béninois, comme Jean Odoutan, y ont présenté leurs œuvres.\n3. Il favorise la diffusion et la reconnaissance du cinéma africain à l'international.\n4. Sa renommée en fait un événement incontournable pour les cinéastes du continent.\n5. Il contribue à la visibilité du cinéma béninois en Afrique de l'Ouest."
            },
            {
                "q": 'Quelle technique artisanale de sculpture, utilisée pour fabriquer masques et statues rituelles, est un savoir-faire transmis au Bénin ?',
                "rep": ['sculpture sur bois'],
                "info": "1. La sculpture sur bois est un art majeur dans plusieurs traditions béninoises.\n2. Elle permet de réaliser des masques utilisés dans les cérémonies Gelede ou Egungun.\n3. Le savoir-faire se transmet souvent de génération en génération au sein d'ateliers familiaux.\n4. Les œuvres sculptées sont aussi vendues comme objets d'art touristique.\n5. Cette tradition artistique reste vivante dans plusieurs régions du pays."
            },
            {
                "q": 'Quel art traditionnel de la forge du fer, lié au culte du dieu Gou (Ogou), est pratiqué par certaines familles au Bénin ?',
                "rep": ['forge traditionnelle', 'metallurgie traditionnelle', 'forge du fer'],
                "info": '1. La forge est traditionnellement associée au dieu Vodoun du fer et de la guerre, Gou.\n2. Certaines familles de forgerons occupent un statut social particulier.\n3. Le fer travaillé sert à fabriquer outils, armes rituelles et objets symboliques.\n4. Cette pratique illustre le lien entre artisanat et spiritualité dans la culture béninoise.\n5. Elle reste pratiquée dans certaines communautés malgré la concurrence industrielle.'
            },
            {
                "q": 'Quel courant musical moderne, mêlant rythmes traditionnels fon et instruments électroniques, émerge auprès des jeunes artistes de Cotonou ?',
                "rep": ['musique urbaine beninoise', 'afro-pop beninois', 'musique urbaine béninoise'],
                "info": "1. Ce courant musical s'inspire des sonorités traditionnelles tout en intégrant des productions modernes.\n2. Il séduit particulièrement la jeunesse urbaine du Bénin.\n3. Il s'inscrit dans une dynamique plus large de musique urbaine ouest-africaine.\n4. Les réseaux sociaux jouent un rôle croissant dans sa diffusion.\n5. Il contribue au renouvellement de la scène musicale béninoise."
            },
            {
                "q": "Quel type d'ornement artistique, peint sur les façades de bâtiments ou de temples Vodoun, est visible notamment à Ouidah et Abomey ?",
                "rep": ['peinture murale', 'fresque'],
                "info": "1. Ces peintures murales représentent souvent des symboles religieux ou royaux.\n2. Elles ornent temples, autels et parfois bâtiments publics.\n3. Elles constituent une forme d'art visuel accessible à tous, en extérieur.\n4. Elles participent à la transmission visuelle de récits religieux et historiques.\n5. Elles attirent l'attention des visiteurs et chercheurs en art africain."
            },
            {
                "q": 'Quel artisanat du tissage, produisant des étoffes traditionnelles à motifs, existe sous diverses formes locales au Bénin ?',
                "rep": ['tissage traditionnel'],
                "info": "1. Le tissage traditionnel produit des étoffes utilisées lors de cérémonies et fêtes.\n2. Les motifs peuvent varier selon les régions et les significations symboliques.\n3. Cet artisanat textile complète la riche tradition du pagne et de la teinture au Bénin.\n4. Il se transmet souvent au sein d'ateliers familiaux.\n5. Il reste un savoir-faire valorisé dans l'artisanat béninois contemporain."
            },
            {
                "q": 'Quel art de la bijouterie traditionnelle, utilisant des perles colorées, est porté lors des cérémonies royales et traditionnelles au Bénin ?',
                "rep": ['bijoux en perles', 'parures de perles'],
                "info": '1. Les perles colorées sont utilisées pour confectionner colliers, bracelets et parures.\n2. Elles sont souvent portées lors de cérémonies royales, religieuses ou familiales.\n3. Certaines parures de perles ont une signification symbolique précise.\n4. Cet artisanat reste pratiqué par des artisans spécialisés au Bénin.\n5. Les bijoux en perles sont aussi devenus des objets de mode contemporains.'
            },
            {
                "q": "Quelle collection permanente, consacrée à l'art et à l'histoire Vodoun, attire chercheurs et touristes au musée d'histoire de Ouidah ?",
                "rep": ['collection vodoun', 'collection vodoun du musee de ouidah'],
                "info": "1. Le musée d'histoire de Ouidah occupe l'ancien fort portugais de la ville.\n2. Il conserve des objets rituels, statues et documents liés au culte Vodoun.\n3. Il retrace aussi l'histoire de la traite négrière et du royaume du Dahomey.\n4. Cette collection attire chercheurs en anthropologie et touristes du monde entier.\n5. Elle constitue une ressource précieuse pour l'étude du patrimoine religieux béninois."
            },
            {
                "q": "Quelle grande biennale d'art contemporain africain, basée à Dakar, a permis à plusieurs artistes béninois de se faire connaître à l'international ?",
                "rep": ["dak'art", 'biennale de dakar'],
                "info": "1. Dak'Art est l'une des plus importantes biennales d'art contemporain africain.\n2. Des artistes béninois, comme Romuald Hazoumè, y ont présenté leurs œuvres.\n3. Elle constitue une vitrine majeure pour la création artistique du continent.\n4. Elle favorise les échanges entre artistes africains et internationaux.\n5. Elle contribue à la reconnaissance mondiale de l'art contemporain ouest-africain."
            },
            {
                "q": "Quelle forme d'art oratoire, consistant à réciter poèmes ou louanges en l'honneur des ancêtres ou des divinités, accompagne souvent les cérémonies artistiques béninoises ?",
                "rep": ['poesie orale', 'louanges', 'poésie orale'],
                "info": '1. La poésie orale occupe une place importante dans les cérémonies traditionnelles béninoises.\n2. Elle peut honorer des ancêtres, des divinités ou des figures historiques.\n3. Elle est souvent accompagnée de musique et de danse.\n4. Cette tradition orale complète la transmission historique et culturelle du pays.\n5. Elle reste vivante lors de nombreuses cérémonies familiales et religieuses.'
            },
            {
                "q": "Quel type d'espace culturel s'est développé à Cotonou pour soutenir les jeunes créateurs béninois, en complément de la Fondation Zinsou ?",
                "rep": ["galerie d'art contemporain", "galerie d'art"],
                "info": "1. Plusieurs galeries d'art contemporain ont émergé à Cotonou ces dernières années.\n2. Elles offrent un espace d'exposition aux jeunes artistes béninois.\n3. Elles complètent l'action de fondations culturelles comme la Fondation Zinsou.\n4. Elles participent à la structuration d'une véritable scène artistique locale.\n5. Elles contribuent à la professionnalisation du secteur culturel béninois."
            },
            {
                "q": 'Quel type de costume scénique, richement décoré de perles, miroirs et tissus colorés, est porté lors des spectacles Egungun et Gelede ?',
                "rep": ['costume rituel'],
                "info": "1. Ces costumes sont conçus pour impressionner et incarner symboliquement des esprits ou ancêtres.\n2. Leur fabrication demande un grand savoir-faire artisanal et artistique.\n3. Ils sont portés lors de performances publiques mêlant danse, musique et théâtre rituel.\n4. Chaque détail du costume peut avoir une signification symbolique précise.\n5. Ils constituent une forme d'art total mêlant sculpture, textile et performance."
            },
            {
                "q": "Quelle forme d'art populaire, peinte sur les carrosseries des taxis-motos (zémidjans) ou des bus, est une expression visuelle très présente dans les rues du Bénin ?",
                "rep": ['art des zemidjans', 'decoration de motos-taxis', 'art des zémidjans'],
                "info": "1. Les zémidjans, taxis-motos emblématiques du Bénin, sont parfois décorés de couleurs et de motifs.\n2. Cette décoration constitue une forme d'expression artistique populaire et urbaine.\n3. Elle reflète souvent l'humour, les croyances ou les références culturelles de leurs propriétaires.\n4. Elle participe à l'identité visuelle très particulière des rues béninoises.\n5. Elle illustre la créativité artistique présente même dans la vie quotidienne."
            },
        ]
    },
    "10": {
        "nom": "Football & Sport",
        "icone": "⚽",
        "color": "#FFEB3B",
        "questions": [
            {
                "q": "Quel est le surnom de l'équipe nationale de football masculine du Bénin ?",
                "rep": [
                    "les ecureuils",
                    "ecureuils",
                    "les écureuils"
                ],
                "info": "1. L'équipe nationale est surnommée 'Les Écureuils'.\n2. Le Bénin a disputé sa première Coupe d'Afrique des Nations en 2004.\n3. L'équipe porte traditionnellement le vert et le jaune.\n4. Le pays n'a encore jamais remporté la CAN.\n5. Les Écureuils ont connu leurs meilleurs résultats dans les années 2000-2010."
            },
            {
                "q": "En quelle année l'équipe nationale béninoise a-t-elle disputé sa toute première Coupe d'Afrique des Nations (CAN) ?",
                "rep": [
                    "2004"
                ],
                "info": "1. Le Bénin a participé pour la première fois à la CAN en 2004, en Tunisie.\n2. Cette qualification historique a marqué un tournant pour le football béninois.\n3. L'équipe a depuis participé à plusieurs autres éditions de la compétition.\n4. Le pays a atteint les quarts de finale lors de la CAN 2019 en Égypte.\n5. Cette performance de 2019 reste le meilleur résultat de l'histoire des Écureuils."
            },
            {
                "q": "Quel milieu de terrain béninois a brillé en Premier League anglaise, notamment à Sunderland et West Bromwich Albion ?",
                "rep": [
                    "stephane sessegnon",
                    "sessegnon",
                    "stéphane sessegnon"
                ],
                "info": "1. Stéphane Sessegnon est l'un des plus grands joueurs de l'histoire du football béninois.\n2. Il a évolué en France au Paris Saint-Germain avant de partir en Angleterre.\n3. Il a été plusieurs fois capitaine de l'équipe nationale.\n4. Sa technique et sa vision de jeu en ont fait une référence pour les jeunes joueurs.\n5. Il reste une figure emblématique des Écureuils du Bénin."
            },
            {
                "q": "Quel attaquant béninois a évolué en Ligue 1 française, notamment à Montpellier et Dijon ?",
                "rep": [
                    "steve mounie",
                    "steve mounié"
                ],
                "info": "1. Steve Mounié est un attaquant international béninois né en France.\n2. Il s'est fait connaître en Ligue 1 avant de rejoindre la Premier League avec Huddersfield.\n3. Il est l'un des meilleurs buteurs de l'histoire récente de la sélection béninoise.\n4. Il a aussi joué dans plusieurs championnats européens.\n5. Il incarne la nouvelle génération de footballeurs béninois évoluant à l'étranger."
            },
            {
                "q": "Quel stade de Cotonou est l'un des principaux stades accueillant les matchs de l'équipe nationale ?",
                "rep": [
                    "stade charles de gaulle",
                    "stade de l'amitie",
                    "stade de l'amitié"
                ],
                "info": "1. Le Stade Charles de Gaulle de Porto-Novo a longtemps accueilli les matchs internationaux.\n2. Plusieurs infrastructures sportives modernes ont été construites lors des récentes réformes.\n3. Ces stades servent aussi aux grandes compétitions nationales de football.\n4. Le développement des infrastructures sportives est un axe des politiques publiques récentes.\n5. Ils accueillent également des concerts et événements culturels."
            },
            {
                "q": "Quel sport traditionnel de combat, très populaire dans le Nord du Bénin, est pratiqué notamment lors de la fête de la Gaani ?",
                "rep": [
                    "lutte traditionnelle",
                    "kokowa"
                ],
                "info": "1. La lutte traditionnelle est un sport ancestral très populaire chez les Bariba.\n2. Les champions locaux bénéficient d'un grand prestige social.\n3. Des tournois régionaux rassemblent de nombreux lutteurs chaque année.\n4. Cette pratique se transmet souvent au sein des familles depuis l'enfance.\n5. Elle reste un élément fort de l'identité culturelle du Nord-Bénin."
            },
            {
                "q": "Quel sport, en plein essor au Bénin, voit l'équipe nationale masculine et féminine progresser dans les compétitions africaines ?",
                "rep": [
                    "basketball",
                    "le basket"
                ],
                "info": "1. Le basketball connaît un développement croissant au Bénin depuis les années 2010.\n2. Les sélections nationales masculine et féminine participent à des compétitions régionales.\n3. Plusieurs jeunes joueurs béninois rejoignent des championnats universitaires à l'étranger.\n4. Des infrastructures dédiées se développent progressivement à Cotonou.\n5. Ce sport séduit une jeunesse urbaine en quête de nouvelles disciplines."
            },
            {
                "q": "Quelle discipline olympique individuelle, pratiquée en athlétisme, a permis au Bénin de participer à plusieurs Jeux Olympiques ?",
                "rep": [
                    "athletisme",
                    "athlétisme",
                    "course"
                ],
                "info": "1. Le Bénin participe aux Jeux Olympiques depuis les années 1970.\n2. L'athlétisme reste la discipline la plus représentée pour le pays aux JO.\n3. Des athlètes béninois ont représenté le pays dans les épreuves de sprint.\n4. Le pays envoie aussi des athlètes en taekwondo et en judo selon les éditions.\n5. Le sport béninois reste en développement faute de moyens importants."
            },
            {
                "q": "Quel gardien de but béninois, passé par le FC Lorient en France, a été un pilier des Écureuils lors de la CAN 2019 ?",
                "rep": [
                    "saturnin allagbe",
                    "saturnin allagbé"
                ],
                "info": "1. Saturnin Allagbé a évolué en France au FC Lorient.\n2. Il a été un élément clé du parcours du Bénin en quarts de finale de la CAN 2019.\n3. Son parcours illustre la présence croissante de joueurs béninois en Europe.\n4. Les gardiens béninois sont reconnus pour leur sang-froid en compétition.\n5. Il fait partie de la génération qui a porté les Écureuils à leur meilleur résultat historique."
            },
            {
                "q": "Quelle fédération sportive nationale supervise et organise le football au Bénin ?",
                "rep": [
                    "federation beninoise de football",
                    "fbf",
                    "fédération béninoise de football"
                ],
                "info": "1. La FBF (Fédération Béninoise de Football) gère le football national.\n2. Elle organise le championnat national et supervise les sélections nationales.\n3. Elle est affiliée à la CAF et à la FIFA.\n4. Elle travaille au développement des infrastructures et de la formation des jeunes.\n5. Elle joue un rôle clé dans la promotion du football féminin au Bénin."
            },
            {
                "q": "Quel championnat national régroupe les meilleurs clubs de football professionnels du Bénin ?",
                "rep": [
                    "championnat national",
                    "ligue professionnelle de football",
                    "championnat du benin"
                ],
                "info": "1. Le championnat national de football béninois regroupe les meilleurs clubs du pays.\n2. Il sert de tremplin pour les joueurs souhaitant rejoindre des clubs étrangers.\n3. Plusieurs clubs de Cotonou et Porto-Novo dominent traditionnellement la compétition.\n4. Le vainqueur représente le Bénin dans les compétitions interclubs africaines.\n5. Le développement du championnat reste un enjeu pour la fédération nationale."
            },
            {
                "q": "Quel sport de raquette voit le Bénin progresser timidement au niveau continental, avec quelques championnats régionaux organisés à Cotonou ?",
                "rep": [
                    "tennis",
                    "le tennis"
                ],
                "info": "1. Le tennis se développe progressivement au Bénin, surtout à Cotonou.\n2. Des tournois régionaux et nationaux sont organisés régulièrement.\n3. Ce sport reste pratiqué par un public encore restreint mais croissant.\n4. Des infrastructures privées et publiques soutiennent son développement.\n5. Le pays espère à terme voir émerger des talents pour les compétitions africaines."
            },
            {
                "q": "Quel sport de précision et de force, parfois pratiqué lors des fêtes villageoises, met à l'épreuve l'adresse au tir à l'arc ou avec des armes traditionnelles ?",
                "rep": [
                    "tir traditionnel",
                    "tir a l'arc",
                    "tir à l'arc"
                ],
                "info": "1. Certaines fêtes traditionnelles incluent des démonstrations de tir et d'adresse.\n2. Ces pratiques rappellent les anciennes compétences guerrières des royaumes locaux.\n3. Elles sont souvent associées à des cérémonies culturelles plus larges.\n4. Elles témoignent du lien entre sport, tradition et histoire au Bénin.\n5. Ces démonstrations attirent surtout un public local et touristique."
            },
            {
                "q": "Quel sport collectif féminin connaît un essor récent au Bénin, avec une sélection nationale de plus en plus active ?",
                "rep": [
                    "football feminin",
                    "football féminin"
                ],
                "info": "1. Le football féminin se développe activement au Bénin depuis quelques années.\n2. La sélection nationale féminine participe à des qualifications pour les compétitions africaines.\n3. Des programmes de promotion du sport féminin soutiennent cette progression.\n4. Plusieurs jeunes joueuses béninoises commencent à rejoindre des clubs à l'étranger.\n5. Ce développement s'inscrit dans une volonté plus large d'égalité dans le sport."
            },
            {
                "q": "Quel sport de combat olympique voit quelques athlètes béninois se distinguer lors des compétitions africaines, notamment en taekwondo ou judo ?",
                "rep": [
                    "arts martiaux",
                    "taekwondo",
                    "judo"
                ],
                "info": "1. Le Bénin envoie régulièrement des athlètes en arts martiaux aux compétitions africaines.\n2. Le taekwondo et le judo comptent parmi les disciplines en développement dans le pays.\n3. Plusieurs clubs à Cotonou forment de jeunes pratiquants depuis l'enfance.\n4. Ces disciplines bénéficient d'un encadrement technique en progression.\n5. Elles offrent une diversification du paysage sportif béninois, traditionnellement centré sur le football."
            },
            {
                "q": "Quelle compétition régionale de football, réunissant les pays d'Afrique de l'Ouest, voit parfois participer la sélection ou des clubs béninois ?",
                "rep": ['coupe ufoa', 'ufoa'],
                "info": "1. L'UFOA (Union des Fédérations Ouest-Africaines de Football) organise des compétitions régionales.\n2. Ces tournois permettent aux sélections et clubs ouest-africains de se rencontrer régulièrement.\n3. Ils servent souvent de tremplin avant les grandes compétitions continentales.\n4. Le Bénin y participe à travers ses sélections nationales et certains clubs.\n5. Cette coopération régionale renforce le développement du football en Afrique de l'Ouest."
            },
            {
                "q": 'Quel sport cycliste, avec une fédération active au Bénin, organise notamment le Tour du Bénin chaque année ?',
                "rep": ['cyclisme'],
                "info": "1. Le Tour du Bénin est une compétition cycliste organisée à travers plusieurs villes du pays.\n2. Le cyclisme dispose d'une fédération nationale active au Bénin.\n3. Cette discipline reste moins médiatisée que le football mais se développe progressivement.\n4. Des cyclistes béninois participent parfois à des compétitions régionales africaines.\n5. Le développement des infrastructures routières favorise aussi la pratique de ce sport."
            },
            {
                "q": 'Quel sport de raquette, pratiqué en intérieur avec une petite balle, se développe progressivement dans les clubs urbains du Bénin ?',
                "rep": ['tennis de table', 'ping-pong'],
                "info": "1. Le tennis de table est pratiqué dans plusieurs clubs et écoles au Bénin.\n2. Il nécessite peu d'équipement, ce qui facilite sa popularisation.\n3. Des compétitions nationales et scolaires permettent de repérer de jeunes talents.\n4. Ce sport complète l'offre sportive disponible dans les grandes villes béninoises.\n5. Son développement bénéficie du soutien de structures sportives locales."
            },
            {
                "q": "Quel sport collectif, joué à la main avec un ballon plus petit qu'au football, possède une fédération active et une sélection nationale au Bénin ?",
                "rep": ['handball'],
                "info": "1. Le handball est pratiqué par des équipes masculines et féminines au Bénin.\n2. La fédération béninoise de handball organise des compétitions nationales régulières.\n3. Ce sport collectif complète la diversité de l'offre sportive du pays.\n4. Les sélections nationales participent à certaines compétitions régionales africaines.\n5. Son développement reste cependant plus limité que celui du football."
            },
            {
                "q": "Quel sport collectif, joué au-dessus d'un filet sans contact avec le sol, est aussi pratiqué dans les écoles et clubs béninois ?",
                "rep": ['volleyball', 'volley-ball'],
                "info": '1. Le volleyball est enseigné dans de nombreux établissements scolaires béninois.\n2. Des championnats nationaux amateurs existent pour cette discipline.\n3. Il est pratiqué aussi bien par des équipes masculines que féminines.\n4. Ce sport favorise la pratique sportive collective accessible à de nombreux jeunes.\n5. Son développement reste progressif comparé à des sports plus médiatisés.'
            },
            {
                "q": "Quelle discipline athlétique de vitesse pure, sur une distance de 100 mètres, est l'épreuve la plus emblématique de l'athlétisme béninois ?",
                "rep": ['sprint', '100 metres', '100 mètres'],
                "info": "1. Le sprint reste l'une des disciplines phares de l'athlétisme béninois aux compétitions internationales.\n2. Des athlètes béninois ont représenté le pays aux Jeux Olympiques dans cette discipline.\n3. L'athlétisme béninois se développe avec un encadrement encore limité par rapport à d'autres nations.\n4. Cette discipline reste accessible et populaire dans les compétitions scolaires.\n5. Elle constitue souvent la première discipline pratiquée par les jeunes athlètes du pays."
            },
            {
                "q": "Quel sport de plage, combinant des éléments du volleyball, est parfois pratiqué lors d'événements sportifs et touristiques sur les côtes béninoises ?",
                "rep": ['beach-volley', 'beach volley'],
                "info": "1. Le beach-volley profite du littoral béninois pour se développer lors d'évènements ponctuels.\n2. Il attire un public jeune et dynamique lors des compétitions organisées sur la plage.\n3. Ce sport reste moins structuré que le volleyball en salle au Bénin.\n4. Il contribue à la diversification de l'offre sportive et touristique côtière.\n5. Des tournois informels sont parfois organisés près de Cotonou ou Grand-Popo."
            },
            {
                "q": 'Quelle compétition nationale de football féminin existe au Bénin, en complément du championnat masculin ?',
                "rep": ['championnat national feminin', 'championnat féminin'],
                "info": "1. Le championnat féminin de football se développe progressivement au Bénin.\n2. Il permet l'émergence de nouvelles joueuses pour la sélection nationale.\n3. Le football féminin béninois bénéficie de programmes de soutien spécifiques.\n4. Plusieurs clubs féminins participent régulièrement à ce championnat national.\n5. Son développement s'inscrit dans une volonté plus large d'égalité dans le sport."
            },
            {
                "q": 'Quel sport de combat traditionnel à mains nues, pratiqué dans certaines régions du Nord-Bénin, se distingue de la lutte traditionnelle ?',
                "rep": ['boxe traditionnelle'],
                "info": "1. La boxe traditionnelle se distingue de la lutte par l'utilisation des coups portés aux poings.\n2. Elle est pratiquée lors de certaines fêtes ou rassemblements communautaires.\n3. Des règles coutumières précises encadrent traditionnellement ces affrontements.\n4. Cette pratique reste essentiellement locale et communautaire.\n5. Elle illustre la diversité des sports de combat traditionnels en Afrique de l'Ouest."
            },
            {
                "q": "Quel sport nautique traditionnel, pratiqué sur le lac Nokoué à l'aide de pirogues à la pagaie, donne parfois lieu à des courses ?",
                "rep": ['course de pirogues'],
                "info": "1. Les courses de pirogues sont organisées notamment près de Ganvié, le village lacustre.\n2. Elles mobilisent l'habileté et l'endurance des pagayeurs locaux.\n3. Cette pratique sportive est étroitement liée au mode de vie lacustre traditionnel.\n4. Elle peut être organisée lors de fêtes locales ou d'événements touristiques.\n5. Elle illustre le lien fort entre la culture béninoise et son environnement aquatique."
            },
            {
                "q": 'Quelle fédération internationale régit le football au niveau mondial, à laquelle la Fédération Béninoise de Football est affiliée ?',
                "rep": ['fifa'],
                "info": '1. La FIFA encadre le football au niveau mondial, y compris les compétitions internationales majeures.\n2. La Fédération Béninoise de Football y est affiliée comme membre national.\n3. Cette affiliation permet au Bénin de participer aux éliminatoires de la Coupe du Monde.\n4. La FIFA fixe aussi les règles officielles du jeu appliquées au Bénin.\n5. Elle soutient le développement du football dans les pays membres via divers programmes.'
            },
            {
                "q": 'Quelle confédération continentale régit le football africain, à laquelle le Bénin est affilié via sa fédération nationale ?',
                "rep": ['caf'],
                "info": "1. La CAF (Confédération Africaine de Football) organise notamment la Coupe d'Afrique des Nations.\n2. La Fédération Béninoise de Football y est affiliée comme membre national.\n3. Cette affiliation permet au Bénin de participer aux éliminatoires de la CAN.\n4. La CAF soutient aussi le développement des infrastructures footballistiques sur le continent.\n5. Elle organise plusieurs compétitions interclubs auxquelles peuvent participer des clubs béninois."
            },
            {
                "q": 'Quel sport de lutte olympique, distinct de la lutte traditionnelle africaine, est aussi pratiqué en compétition au Bénin ?',
                "rep": ['lutte olympique'],
                "info": "1. La lutte olympique suit des règles internationales différentes de la lutte traditionnelle locale.\n2. Des athlètes béninois participent parfois à des compétitions régionales dans cette discipline.\n3. Elle complète l'offre sportive de combat disponible dans le pays, avec le judo et le taekwondo.\n4. Son développement reste cependant limité par rapport aux disciplines traditionnelles.\n5. Elle pourrait constituer un vivier de talents pour de futures compétitions africaines."
            },
            {
                "q": "Quel type d'infrastructure sportive moderne a été développé ou rénové récemment pour accueillir les compétitions nationales et internationales au Bénin ?",
                "rep": ['complexe sportif moderne', 'complexe sportif'],
                "info": "1. Plusieurs infrastructures sportives ont été modernisées dans le cadre des réformes récentes.\n2. Ces équipements visent à accueillir des compétitions nationales et internationales.\n3. Ils contribuent aussi au développement de la pratique sportive de masse.\n4. Leur modernisation s'inscrit dans une stratégie plus large de développement des infrastructures.\n5. Ils participent à l'amélioration des conditions d'entraînement des athlètes béninois."
            },
            {
                "q": "Quel grand événement sportif multisports continental voit parfois la participation d'athlètes béninois dans plusieurs disciplines ?",
                "rep": ['jeux africains'],
                "info": '1. Les Jeux Africains réunissent des athlètes de tout le continent dans de nombreuses disciplines.\n2. Le Bénin y participe régulièrement, notamment en athlétisme et en sports de combat.\n3. Cet événement constitue une vitrine importante pour le sport africain.\n4. Il permet aux jeunes athlètes béninois de se confronter à un haut niveau continental.\n5. Sa préparation mobilise les fédérations sportives nationales du pays.'
            },
            {
                "q": 'Quel type de course pédestre populaire, sur des distances de marathon ou de semi-marathon, est parfois organisé dans les grandes villes béninoises comme Cotonou ?',
                "rep": ['marathon', 'course pedestre', 'semi-marathon'],
                "info": '1. Ces courses populaires rassemblent athlètes amateurs et professionnels.\n2. Elles contribuent à la promotion du sport pour tous dans les grandes villes.\n3. Elles sont parfois associées à des causes caritatives ou de sensibilisation.\n4. Leur organisation nécessite une mobilisation logistique et sécuritaire importante.\n5. Elles participent à la dynamique sportive urbaine croissante au Bénin.'
            },
        ]
    }
}


# -------------------------------------------------
#  CONTENU : HISTOIRE COMPLÈTE DU BÉNIN
# -------------------------------------------------


HISTOIRE_BENIN = [
    ("Les origines et les premiers royaumes",
     "Avant la formation du royaume du Dahomey, le territoire de l'actuel Bénin était occupé par plusieurs "
     "royaumes et chefferies : le royaume d'Allada, celui de Porto-Novo (Hogbonou) fondé par les Goun, et "
     "le royaume yoruba de Kétou à l'Est. Ces entités politiques entretenaient des échanges commerciaux et "
     "culturels denses avec leurs voisins, bien avant l'arrivée des Européens sur la côte au XVIIe siècle."),

    ("La fondation du royaume du Dahomey",
     "Vers 1625, le royaume du Dahomey est fondé par les Aja-Fon autour d'Abomey. C'est le roi Houegbadja, "
     "troisième souverain, qui structure véritablement le royaume vers 1645-1685, en posant les bases d'une "
     "monarchie centralisée et guerrière qui dominera la région pendant plus de deux siècles et demi."),

    ("L'expansion et les douze rois du Dahomey",
     "Douze rois se succèdent sur le trône d'Abomey, chacun associé à un animal et un proverbe symboliques. "
     "Le roi Agaja conquiert les royaumes côtiers d'Allada et de Ouidah dans les années 1720, donnant au "
     "Dahomey un accès direct à l'océan et au commerce international, notamment la traite négrière puis, "
     "plus tard, le commerce de l'huile de palme sous le règne de Ghézo au XIXe siècle."),

    ("Les Amazones du Dahomey",
     "Le royaume du Dahomey est resté célèbre pour son corps d'élite féminin, les Agojié, surnommées "
     "'Amazones' par les Européens. Ces guerrières, entraînées dès leur jeune âge, constituaient une force "
     "redoutée et fidèle au roi. Elles ont marqué l'histoire militaire africaine et inspirent encore "
     "aujourd'hui films, romans et œuvres d'art à travers le monde."),

    ("La résistance de Béhanzin et la conquête française",
     "À la fin du XIXe siècle, la France cherche à étendre son influence sur la côte des esclaves. Le roi "
     "Béhanzin, dernier souverain réellement indépendant, mène une résistance acharnée lors des guerres "
     "franco-dahoméennes de 1890 et 1892-1894. Vaincu malgré le courage de ses troupes, il est exilé en "
     "Martinique puis en Algérie, où il meurt en 1906. Ses restes seront rapatriés et inhumés à Abomey en 1928."),

    ("La période coloniale",
     "À partir de 1894, le Dahomey devient une colonie française, intégrée en 1904 à l'Afrique Occidentale "
     "Française (AOF). L'administration coloniale impose de nouvelles structures économiques et "
     "administratives, tout en s'appuyant largement sur l'éducation dispensée localement : le Dahomey "
     "devient un foyer de cadres et de fonctionnaires pour toute l'AOF, ce qui lui vaut le surnom de "
     "'Quartier Latin de l'Afrique'."),

    ("L'indépendance et les premières années (1960-1972)",
     "Le Dahomey accède à l'indépendance le 1er août 1960, avec Hubert Maga comme premier président. Les "
     "quinze années qui suivent sont marquées par une grande instabilité politique, avec de nombreux "
     "changements de régime et un partage du pouvoir entre les trois grandes figures politiques du pays : "
     "Hubert Maga, Sourou-Migan Apithy et Justin Ahomadegbé, chacun représentant une région du pays."),

    ("La République Populaire du Bénin (1972-1990)",
     "Le 26 octobre 1972, Mathieu Kérékou prend le pouvoir par un coup d'État. En 1975, il renomme le pays "
     "'République Populaire du Bénin' et proclame le marxisme-léninisme comme idéologie officielle de "
     "l'État. Cette période voit la nationalisation de nombreux secteurs économiques et un strict contrôle "
     "politique, avant que la crise économique des années 1980 ne fragilise durablement le régime."),

    ("La Conférence Nationale de 1990",
     "Face à la crise économique et sociale, Mathieu Kérékou accepte la tenue d'une Conférence Nationale des "
     "Forces Vives de la Nation en février 1990. Cet événement historique, pacifique et sans effusion de "
     "sang, marque la fin du parti unique et l'adoption d'une nouvelle Constitution démocratique en "
     "décembre 1990. Le Bénin devient ainsi un modèle de transition démocratique pour toute l'Afrique."),

    ("Le renouveau démocratique (1991-2016)",
     "Nicéphore Soglo devient le premier président élu démocratiquement en 1991. Mathieu Kérékou revient "
     "ensuite au pouvoir par les urnes en 1996 et 2001, avant de céder la place à Thomas Boni Yayi, élu en "
     "2006 et réélu en 2011. Cette période consolide les institutions démocratiques, la liberté de la "
     "presse et l'alternance pacifique, qui font la réputation du Bénin dans la sous-région."),

    ("Le Bénin des réformes (2016-2026)",
     "Patrice Talon, élu président en 2016 puis réélu en 2021, engage de profondes réformes économiques, "
     "institutionnelles et infrastructurelles à travers le Programme d'Action du Gouvernement (PAG). Son "
     "ministre des Finances, Romuald Wadagni, devient à son tour président en mai 2026, sous un nouveau "
     "régime constitutionnel instaurant un mandat présidentiel unique de sept ans accompagné d'un "
     "vice-président."),

    ("Un patrimoine reconnu dans le monde entier",
     "Les palais royaux d'Abomey sont inscrits au patrimoine mondial de l'UNESCO depuis 1985. La route des "
     "esclaves de Ouidah et la forêt sacrée de Kpassè témoignent du passé douloureux de la traite négrière, "
     "tandis que les masques Gelede sont reconnus comme patrimoine culturel immatériel de l'humanité. Le "
     "Bénin demeure aujourd'hui le berceau mondial du culte Vodoun, officiellement reconnu comme religion "
     "depuis 1992."),
]

# -------------------------------------------------
#  BADGES (déblocables, conditions réelles et vérifiables)
# -------------------------------------------------

BADGES_BASE = [
    {"id": "debutant", "nom": "Premiers pas", "icone": "🌱",
     "description": "Termine ton premier quiz."},
    {"id": "dix_quiz", "nom": "Habitué", "icone": "📘",
     "description": "Termine 10 quiz."},
    {"id": "cinquante_quiz", "nom": "Passionné", "icone": "📚",
     "description": "Termine 50 quiz."},
    {"id": "cent_quiz", "nom": "Encyclopédie vivante", "icone": "🧠",
     "description": "Termine 100 quiz."},
    {"id": "sans_faute", "nom": "Sans-faute", "icone": "💯",
     "description": "Obtiens 100% à un quiz, toutes catégories confondues."},
    {"id": "toutes_parfaites", "nom": "Maître du Bénin", "icone": "👑",
     "description": "Obtiens 100% dans chacune des 10 catégories."},
    {"id": "serie_3", "nom": "Trois de suite", "icone": "🔥",
     "description": "Réussis 3 quiz parfaits à la suite."},
    {"id": "serie_10", "nom": "Série légendaire", "icone": "⚡",
     "description": "Réussis 10 quiz parfaits à la suite."},
    {"id": "survivant", "nom": "Survivant", "icone": "❤️",
     "description": "Termine un quiz en mode Survie sans perdre toutes tes vies."},
    {"id": "eclair", "nom": "Éclair", "icone": "⏱️",
     "description": "Réussis un quiz parfait en mode Chrono."},
    {"id": "duelliste", "nom": "Duelliste", "icone": "🤝",
     "description": "Termine un quiz en mode Duo."},
    {"id": "niveau_5", "nom": "Niveau 5", "icone": "⭐",
     "description": "Atteins le niveau 5."},
    {"id": "niveau_10", "nom": "Niveau 10", "icone": "🌟",
     "description": "Atteins le niveau 10."},
    {"id": "xp_5000", "nom": "Expert XP", "icone": "💎",
     "description": "Cumule 5000 XP."},
]


def badges_categories():
    """Génère dynamiquement un badge 'Maître en ...' pour chaque catégorie du quiz."""
    badges = []
    for cle, cat in QUESTIONS.items():
        badges.append({
            "id": "parfait_" + cle,
            "nom": "Maître en {}".format(cat["nom"]),
            "icone": cat.get("icone", "🏅"),
            "description": "Obtiens 100% à un quiz de la catégorie {}.".format(cat["nom"]),
        })
    return badges


def toutes_les_badges():
    return BADGES_BASE + badges_categories()


def recalculer_badges(data):
    """Recalcule l'ensemble des badges débloqués à partir de l'état actuel du profil."""
    debloques = set()
    stats = data["stats"]

    if stats["total"] >= 1:
        debloques.add("debutant")
    if stats["total"] >= 10:
        debloques.add("dix_quiz")
    if stats["total"] >= 50:
        debloques.add("cinquante_quiz")
    if stats["total"] >= 100:
        debloques.add("cent_quiz")
    if data["record"] >= 100:
        debloques.add("sans_faute")

    for cle in data.get("categories_parfaites", []):
        debloques.add("parfait_" + cle)

    cles_categories = set(QUESTIONS.keys())
    if cles_categories and cles_categories.issubset(set(data.get("categories_parfaites", []))):
        debloques.add("toutes_parfaites")

    if data.get("meilleure_serie", 0) >= 3:
        debloques.add("serie_3")
    if data.get("meilleure_serie", 0) >= 10:
        debloques.add("serie_10")

    if "survie_ok" in data.get("modes_reussis", []):
        debloques.add("survivant")
    if "chrono_parfait" in data.get("modes_reussis", []):
        debloques.add("eclair")
    if "duo" in data.get("modes_reussis", []):
        debloques.add("duelliste")

    if data["level"] >= 5:
        debloques.add("niveau_5")
    if data["level"] >= 10:
        debloques.add("niveau_10")
    if data["xp"] >= 5000:
        debloques.add("xp_5000")

    return debloques


def normaliser(texte):
    texte = "".join(c for c in unicodedata.normalize("NFD", texte) if unicodedata.category(c) != "Mn")
    return texte.lower().strip()


def verifier_reponse(saisie, reponses_acceptees):
    saisie_n = normaliser(saisie)
    if len(saisie_n) <= 1:
        return False
    for r in reponses_acceptees:
        r_n = normaliser(r)
        if r_n in saisie_n or saisie_n in r_n:
            return True
    return False


def message_resultat(pourcentage):
    if pourcentage >= 90:
        return "Excellent ! Tu es un véritable expert du Bénin !"
    if pourcentage >= 70:
        return "Très bien ! Tu connais bien le sujet."
    if pourcentage >= 50:
        return "Pas mal ! Continue à apprendre et tu progresseras vite."
    if pourcentage >= 30:
        return "Tu peux faire mieux : retente ta chance !"
    return "Courage ! Relis l'Histoire du Bénin et réessaie."


def couleur_resultat(pourcentage):
    if pourcentage >= 70:
        return VERT_FONCE
    if pourcentage >= 50:
        return get_color_from_hex("#A36A00")
    return ROUGE


# -------------------------------------------------
#  SAUVEGARDE DU PROFIL JOUEUR
# -------------------------------------------------

class DataManager:
    @staticmethod
    def get_path():
        try:
            dossier = App.get_running_app().user_data_dir
        except Exception:
            dossier = "."
        return os.path.join(dossier, "profil_quiz_benin.json")

    @staticmethod
    def defaut():
        return {
            "name": "",
            "xp": 0,
            "level": 1,
            "streak": 0,
            "meilleure_serie": 0,
            "stats": {"total": 0, "correct": 0, "wrong": 0},
            "best_scores": {},
            "categories_parfaites": [],
            "modes_reussis": [],
            "badges": [],
            "record": 0.0,
            "son": True,
        }

    @staticmethod
    def load():
        default = DataManager.defaut()
        chemin = DataManager.get_path()
        if os.path.exists(chemin):
            try:
                with open(chemin, "r", encoding="utf-8") as f:
                    sauvegarde = json.load(f)
                fusion = {**default, **sauvegarde}
                fusion["stats"] = {**default["stats"], **sauvegarde.get("stats", {})}
                return fusion
            except Exception:
                return default
        return default

    @staticmethod
    def save(data):
        try:
            with open(DataManager.get_path(), "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False)
        except Exception:
            pass


# -------------------------------------------------
#  ÉCRANS DE L'APPLICATION
# -------------------------------------------------

class BienvenueScreen(Screen):
    """Premier écran affiché au lancement : un mot de bienvenue classique et soigné."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        racine = BoxLayout(orientation="vertical", padding=[30, 56, 30, 30], spacing=16)

        ancre = AnchorLayout(anchor_x="center", size_hint=(1, 0.18))
        ancre.add_widget(DrapeauBenin(size_hint=(None, None), size=(dp(140), dp(94))))
        racine.add_widget(ancre)

        titre = Label(text="QUIZ BÉNIN PREMIUM", font_size="25sp", bold=True,
                       color=VERT_FONCE, size_hint=(1, None), height=dp(38))
        racine.add_widget(titre)

        filet = Label(text="— • —", font_size="14sp", color=BORDURE,
                       size_hint=(1, None), height=dp(20))
        racine.add_widget(filet)

        scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        carte = Carte(orientation="vertical", padding=[26, 24, 26, 24], spacing=16, size_hint=(1, None))
        carte.bind(minimum_height=carte.setter("height"))

        accroche = paragraphe_repliable(
            "Soyez les bienvenus sur Quiz Bénin.",
            taille="19sp", couleur=VERT_FONCE, gras=True, alignement="center")
        carte.add_widget(accroche)

        texte_accueil = paragraphe_repliable(
            "Testez et approfondissez vos connaissances sur l'histoire, la géographie, "
            "les traditions et les richesses du Bénin. Des royaumes du Dahomey à la "
            "République d'aujourd'hui, en passant par sa culture, son art et sa cuisine, "
            "laissez-vous guider à la découverte de ce pays d'Afrique de l'Ouest, riche "
            "d'un héritage que nous avons à cœur de vous faire connaître et aimer.\n\n"
            "Que vous soyez novice ou déjà passionné, cette application vous accompagnera "
            "avec plaisir, question après question, vers une meilleure connaissance du Bénin.",
            taille="15sp", couleur=TEXTE, alignement="center")
        carte.add_widget(texte_accueil)

        signature = paragraphe_repliable(
            "Bienvenue, et bon voyage au cœur du Bénin.",
            taille="14sp", couleur=TEXTE_SECONDAIRE, gras=True, alignement="center")
        carte.add_widget(signature)

        scroll.add_widget(carte)
        racine.add_widget(scroll)

        bouton = BoutonArrondi(text="Entrer", couleur=VERT, font_size="18sp",
                                size_hint=(1, None), height=dp(58))
        bouton.bind(on_release=self.continuer)
        racine.add_widget(bouton)

        self.add_widget(racine)

    def continuer(self, instance):
        self.manager.current = "accueil"


class AccueilScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        racine = BoxLayout(orientation="vertical", padding=[28, 50, 28, 28], spacing=14)

        ancre = AnchorLayout(anchor_x="center", size_hint=(1, 0.20))
        ancre.add_widget(DrapeauBenin(size_hint=(None, None), size=(dp(150), dp(100))))
        racine.add_widget(ancre)

        titre = Label(text="QUIZ BÉNIN PREMIUM", font_size="26sp", bold=True,
                       color=VERT_FONCE, size_hint=(1, 0.10))
        racine.add_widget(titre)

        nb_questions_total = sum(len(c["questions"]) for c in QUESTIONS.values())
        sous_titre = Label(text="{} questions • {} catégories • Badges • XP".format(
                                nb_questions_total, len(QUESTIONS)),
                            font_size="14sp", color=TEXTE_SECONDAIRE, size_hint=(1, 0.07))
        racine.add_widget(sous_titre)

        carte = Carte(orientation="vertical", padding=[24, 22, 24, 22], spacing=14, size_hint=(1, 0.34))
        self.label_invite = Label(text="Ton nom, champion ?", font_size="14sp",
                                   color=TEXTE_SECONDAIRE, size_hint=(1, 0.3))
        carte.add_widget(self.label_invite)
        self.name_input = TextInput(
            hint_text="Ex : Yassine", multiline=False, font_size="19sp",
            background_color=(1, 1, 1, 1), foreground_color=TEXTE,
            hint_text_color=TEXTE_SECONDAIRE, cursor_color=VERT,
            padding=[14, 14, 14, 14], size_hint=(1, 0.35),
        )
        carte.add_widget(self.name_input)

        self.bouton = BoutonArrondi(text="Commencer", couleur=VERT, font_size="19sp", size_hint=(1, 0.35))
        self.bouton.bind(on_release=self.commencer)
        carte.add_widget(self.bouton)

        racine.add_widget(carte)
        racine.add_widget(Widget(size_hint=(1, 0.24)))
        self.add_widget(racine)

    def on_pre_enter(self):
        app = App.get_running_app()
        if app.data.get("name"):
            self.name_input.text = app.data["name"]
            self.label_invite.text = "Content de te revoir !"
            self.bouton.text = "Continuer"

    def commencer(self, instance):
        app = App.get_running_app()
        nom = self.name_input.text.strip() or "Champion"
        app.data["name"] = nom
        DataManager.save(app.data)
        self.manager.get_screen("menu").maj_accueil()
        self.manager.current = "menu"


class MenuScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        racine = BoxLayout(orientation="vertical")
        self.en_tete = EnTete(titre="Quiz Bénin Premium")
        racine.add_widget(self.en_tete)

        scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        self.corps = BoxLayout(orientation="vertical", padding=[20, 16, 20, 20], spacing=14,
                                size_hint_y=None)
        self.corps.bind(minimum_height=self.corps.setter("height"))
        scroll.add_widget(self.corps)
        racine.add_widget(scroll)
        self.add_widget(racine)

    def maj_accueil(self):
        app = App.get_running_app()
        self.corps.clear_widgets()

        self.greeting = Label(text="Salut {} !".format(app.data["name"]), font_size="20sp",
                               bold=True, color=TEXTE, size_hint=(1, None), height=dp(30))
        self.corps.add_widget(self.greeting)

        carte_xp = Carte(orientation="vertical", padding=[16, 12, 16, 12], spacing=6,
                          size_hint=(1, None))
        carte_xp.bind(minimum_height=carte_xp.setter("height"))
        ligne_xp = paragraphe_repliable(
            "Niveau {} • {} XP".format(app.data["level"], app.data["xp"]),
            taille="14sp", couleur=VERT_FONCE, gras=True, alignement="left")
        carte_xp.add_widget(ligne_xp)
        barre = BarreProgression(couleur=JAUNE, size_hint=(1, None), height=dp(14))
        barre.definir_ratio((app.data["xp"] % 1000) / 1000.0)
        carte_xp.add_widget(barre)
        record_label = paragraphe_repliable(
            "🏅 Record personnel : {}%  •  🔥 Meilleure série : {}".format(
                app.data["record"], app.data["meilleure_serie"]),
            taille="12.5sp", couleur=TEXTE_SECONDAIRE, alignement="left")
        carte_xp.add_widget(record_label)
        self.corps.add_widget(carte_xp)

        titre_cat = Label(text="Choisis une catégorie", font_size="15sp", bold=True,
                           color=TEXTE_SECONDAIRE, size_hint=(1, None), height=dp(26))
        self.corps.add_widget(titre_cat)

        grid = GridLayout(cols=2, spacing=12, size_hint=(1, None))
        grid.bind(minimum_height=grid.setter("height"))

        cles = sorted(QUESTIONS.keys(), key=lambda c: int(c))
        for cle in cles:
            cat = QUESTIONS[cle]
            btn = BoutonArrondi(
                text="{}\n{}".format(cat["icone"], cat["nom"]), couleur=VERT,
                font_size="14.5sp", halign="center", size_hint=(1, None), height=dp(86),
            )
            btn.cle = cle
            btn.bind(on_release=self.choisir_categorie)
            grid.add_widget(btn)

        btn_melange = BoutonArrondi(
            text="🔀\nQuiz Mélangé", couleur=JAUNE, texte_couleur=VERT_FONCE,
            font_size="14.5sp", halign="center", size_hint=(1, None), height=dp(86),
        )
        btn_melange.cle = "melange"
        btn_melange.bind(on_release=self.choisir_categorie)
        grid.add_widget(btn_melange)

        self.corps.add_widget(grid)

        titre_plus = Label(text="Plus", font_size="15sp", bold=True,
                            color=TEXTE_SECONDAIRE, size_hint=(1, None), height=dp(26))
        self.corps.add_widget(titre_plus)

        liens = [
            ("📖  Histoire du Bénin", BLEU_LECTURE, "histoire_benin"),
            ("🏆  Mes badges", VERT_FONCE, "badges"),
            ("📊  Mes statistiques", VERT_FONCE, "stats"),
            ("👤  Mon profil", VERT_FONCE, "profil"),
            ("⚙️  Paramètres", GRIS_INFO, "parametres"),
            ("ℹ️  À propos de l'application", GRIS_INFO, "apropos"),
        ]
        for texte, couleur, ecran in liens:
            btn = BoutonContour(text=texte, couleur=couleur, font_size="14.5sp",
                                 size_hint=(1, None), height=dp(52))
            btn.ecran = ecran
            btn.bind(on_release=self.aller_vers)
            self.corps.add_widget(btn)

    def choisir_categorie(self, instance):
        app = App.get_running_app()
        app.pending_categorie = instance.cle
        self.manager.current = "mode_select"

    def aller_vers(self, instance):
        self.manager.current = instance.ecran


class ModeSelectScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        racine = BoxLayout(orientation="vertical")
        self.en_tete = EnTete(titre="Choisis un mode", on_back=self.retour_menu)
        racine.add_widget(self.en_tete)

        corps = BoxLayout(orientation="vertical", padding=[24, 20, 24, 20], spacing=14)

        self.label_categorie = Label(text="", font_size="18sp", bold=True, color=TEXTE,
                                      size_hint=(1, 0.12))
        corps.add_widget(self.label_categorie)

        btn_classique = BoutonArrondi(text="🎯  Classique\nSans pression, à ton rythme",
                                       couleur=VERT, font_size="15sp", halign="center",
                                       size_hint=(1, 0.19))
        btn_classique.mode = "classique"
        btn_classique.bind(on_release=self.choisir_mode)
        corps.add_widget(btn_classique)

        btn_chrono = BoutonArrondi(text="⏱️  Chrono\n15 secondes par question",
                                    couleur=BLEU_LECTURE, font_size="15sp", halign="center",
                                    size_hint=(1, 0.19))
        btn_chrono.mode = "chrono"
        btn_chrono.bind(on_release=self.choisir_mode)
        corps.add_widget(btn_chrono)

        btn_survie = BoutonArrondi(text="❤️  Survie\n3 vies, à la première faute en moins",
                                    couleur=VERT_FONCE, font_size="15sp", halign="center",
                                    size_hint=(1, 0.19))
        btn_survie.mode = "survie"
        btn_survie.bind(on_release=self.choisir_mode)
        corps.add_widget(btn_survie)

        btn_duo = BoutonArrondi(text="🤝  Duo\nÀ deux, chacun son tour",
                                 couleur=JAUNE, texte_couleur=VERT_FONCE, font_size="15sp",
                                 halign="center", size_hint=(1, 0.19))
        btn_duo.mode = "duo"
        btn_duo.bind(on_release=self.choisir_mode)
        corps.add_widget(btn_duo)

        corps.add_widget(Widget(size_hint=(1, 0.10)))
        racine.add_widget(corps)
        self.add_widget(racine)

    def on_pre_enter(self):
        app = App.get_running_app()
        cle = app.pending_categorie
        if cle == "melange":
            self.label_categorie.text = "🔀  Quiz Mélangé"
        else:
            cat = QUESTIONS[cle]
            self.label_categorie.text = "{}  {}".format(cat["icone"], cat["nom"])

    def choisir_mode(self, instance):
        app = App.get_running_app()
        if instance.mode == "duo":
            self.manager.current = "duo_setup"
        else:
            app.demarrer_quiz(app.pending_categorie, instance.mode)

    def retour_menu(self, instance):
        self.manager.current = "menu"


class DuoSetupScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        racine = BoxLayout(orientation="vertical")
        self.en_tete = EnTete(titre="Mode Duo", on_back=self.retour)
        racine.add_widget(self.en_tete)

        corps = BoxLayout(orientation="vertical", padding=[28, 30, 28, 28], spacing=16)

        carte = Carte(orientation="vertical", padding=[24, 22, 24, 22], spacing=14, size_hint=(1, 0.5))
        carte.add_widget(Label(text="Nom du Joueur 2 ?", font_size="15sp",
                                color=TEXTE_SECONDAIRE, size_hint=(1, 0.3)))
        self.name_input2 = TextInput(
            hint_text="Ex : Sarah", multiline=False, font_size="19sp",
            background_color=(1, 1, 1, 1), foreground_color=TEXTE,
            hint_text_color=TEXTE_SECONDAIRE, cursor_color=VERT,
            padding=[14, 14, 14, 14], size_hint=(1, 0.4),
        )
        carte.add_widget(self.name_input2)
        corps.add_widget(carte)

        btn = BoutonArrondi(text="Commencer le duel", couleur=JAUNE, texte_couleur=VERT_FONCE,
                             font_size="18sp", size_hint=(1, 0.18))
        btn.bind(on_release=self.commencer)
        corps.add_widget(btn)

        corps.add_widget(Widget(size_hint=(1, 0.3)))
        racine.add_widget(corps)
        self.add_widget(racine)

    def commencer(self, instance):
        app = App.get_running_app()
        app.player2_name = self.name_input2.text.strip() or "Joueur 2"
        app.demarrer_quiz(app.pending_categorie, "duo")

    def retour(self, instance):
        self.manager.current = "mode_select"


class QuizScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        racine = BoxLayout(orientation="vertical")
        self.en_tete = EnTete(titre="Quiz", on_back=self.retour_menu)
        racine.add_widget(self.en_tete)

        corps = BoxLayout(orientation="vertical", padding=[20, 14, 20, 16], spacing=10)

        ligne_info = BoxLayout(orientation="horizontal", size_hint=(1, 0.055))
        self.compteur = Label(text="", font_size="14sp", color=TEXTE_SECONDAIRE, halign="left")
        texte_repliable(self.compteur)
        ligne_info.add_widget(self.compteur)
        self.info_mode = Label(text="", font_size="14sp", bold=True, color=VERT_FONCE, halign="right")
        texte_repliable(self.info_mode)
        ligne_info.add_widget(self.info_mode)
        corps.add_widget(ligne_info)

        self.barre_temps = BarreProgression(couleur=BLEU_LECTURE, size_hint=(1, 0.018))
        corps.add_widget(self.barre_temps)

        carte_question = Carte(orientation="vertical", padding=[20, 18, 20, 18], size_hint=(1, 0.26))
        self.question_label = Label(text="", font_size="20sp", bold=True, color=TEXTE)
        texte_repliable(self.question_label)
        carte_question.add_widget(self.question_label)
        corps.add_widget(carte_question)

        self.reponse_input = TextInput(
            hint_text="Ta réponse...", multiline=False, font_size="19sp",
            background_color=(1, 1, 1, 1), foreground_color=TEXTE,
            hint_text_color=TEXTE_SECONDAIRE, cursor_color=VERT,
            padding=[14, 14, 14, 14], size_hint=(1, 0.11),
        )
        corps.add_widget(self.reponse_input)

        scroll_feedback = ScrollView(size_hint=(1, 0.34), do_scroll_x=False)
        self.carte_feedback = Carte(orientation="vertical", padding=[18, 14, 18, 14],
                                     size_hint=(1, None))
        self.carte_feedback.bind(minimum_height=self.carte_feedback.setter("height"))
        self.feedback_label = paragraphe_repliable("", taille="15sp", couleur=TEXTE, gras=True,
                                                     alignement="left")
        self.carte_feedback.add_widget(self.feedback_label)
        scroll_feedback.add_widget(self.carte_feedback)
        corps.add_widget(scroll_feedback)

        self.action_btn = BoutonArrondi(text="Valider", couleur=VERT, font_size="19sp", size_hint=(1, 0.135))
        self.action_btn.bind(on_release=self.action)
        corps.add_widget(self.action_btn)

        racine.add_widget(corps)
        self.add_widget(racine)
        self.mode = "valider"
        self._event_chrono = None

    def retour_menu(self, instance):
        if self._event_chrono:
            Clock.unschedule(self._event_chrono)
            self._event_chrono = None
        self.manager.get_screen("menu").maj_accueil()
        self.manager.current = "menu"

    def on_leave(self):
        if self._event_chrono:
            Clock.unschedule(self._event_chrono)
            self._event_chrono = None

    def afficher_question(self):
        app = App.get_running_app()
        total = len(app.quiz_questions)
        self.compteur.text = "Question {}/{}".format(app.quiz_index + 1, total)

        if app.game_mode == "survie":
            self.info_mode.text = "❤️" * app.lives
        elif app.game_mode == "duo":
            joueur = app.data["name"] if app.turn == 1 else app.player2_name
            self.info_mode.text = "Tour de {}".format(joueur)
        else:
            self.info_mode.text = ""

        q = app.quiz_questions[app.quiz_index]
        self.question_label.text = q["q"]
        self.reponse_input.text = ""
        self.reponse_input.disabled = False
        self.feedback_label.text = "Tape ta réponse puis appuie sur Valider."
        self.feedback_label.color = TEXTE_SECONDAIRE
        self.carte_feedback.definir_teinte(CARTE)
        self.action_btn.text = "Valider"
        self.action_btn.definir_couleur(VERT)
        self.mode = "valider"

        if self._event_chrono:
            Clock.unschedule(self._event_chrono)
            self._event_chrono = None

        if app.game_mode == "chrono":
            app.temps_restant = 15
            self.barre_temps.definir_ratio(1.0, couleur=BLEU_LECTURE)
            self._event_chrono = Clock.schedule_interval(self._tic_chrono, 1)
        else:
            self.barre_temps.definir_ratio(0.0)

    def _tic_chrono(self, dt):
        app = App.get_running_app()
        app.temps_restant -= 1
        ratio = max(app.temps_restant, 0) / 15.0
        couleur = ROUGE if app.temps_restant <= 5 else BLEU_LECTURE
        self.barre_temps.definir_ratio(ratio, couleur=couleur)
        if app.temps_restant <= 0:
            Clock.unschedule(self._event_chrono)
            self._event_chrono = None
            self.action(None, expiration=True)

    def action(self, instance, expiration=False):
        app = App.get_running_app()
        if self.mode == "valider":
            if self._event_chrono:
                Clock.unschedule(self._event_chrono)
                self._event_chrono = None

            q = app.quiz_questions[app.quiz_index]
            correct = (not expiration) and verifier_reponse(self.reponse_input.text, q["rep"])

            if correct:
                if app.game_mode == "duo" and app.turn == 2:
                    app.score2 += 1
                else:
                    app.score += 1
                self.feedback_label.text = "✅ Correct !\n\n💡 {}".format(q["info"])
                self.feedback_label.color = VERT_FONCE
                self.carte_feedback.definir_teinte(TEINTE_CORRECT)
            else:
                if expiration:
                    entete = "⏱️ Temps écoulé ! Bonne réponse : {}".format(q["rep"][0])
                else:
                    entete = "❌ Faux ! Bonne réponse : {}".format(q["rep"][0])
                self.feedback_label.text = "{}\n\n💡 {}".format(entete, q["info"])
                self.feedback_label.color = ROUGE
                self.carte_feedback.definir_teinte(TEINTE_FAUX)
                if app.game_mode == "survie":
                    app.lives -= 1

            if app.game_mode == "duo":
                app.turn = 2 if app.turn == 1 else 1

            fin_anticipee = app.game_mode == "survie" and app.lives <= 0
            if fin_anticipee or app.quiz_index + 1 >= len(app.quiz_questions):
                self.action_btn.text = "Voir le résultat"
            else:
                self.action_btn.text = "Question suivante"
            self.action_btn.definir_couleur(VERT_FONCE)
            self.reponse_input.disabled = True
            self.mode = "suivant"
        else:
            app.quiz_index += 1
            fin_anticipee = app.game_mode == "survie" and app.lives <= 0
            if fin_anticipee or app.quiz_index >= len(app.quiz_questions):
                app.terminer_quiz()
            else:
                self.afficher_question()


class ResultatScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        racine = BoxLayout(orientation="vertical")
        self.en_tete = EnTete(titre="Résultat")
        racine.add_widget(self.en_tete)

        scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        corps = BoxLayout(orientation="vertical", padding=[28, 26, 28, 24], spacing=14,
                           size_hint_y=None)
        corps.bind(minimum_height=corps.setter("height"))

        self.carte = Carte(orientation="vertical", padding=[24, 22, 24, 22], spacing=8,
                            size_hint=(1, None))
        self.carte.bind(minimum_height=self.carte.setter("height"))
        self.score_label = Label(text="", font_size="28sp", bold=True, color=TEXTE,
                                  size_hint=(1, None), height=dp(46))
        self.carte.add_widget(self.score_label)
        self.score2_label = Label(text="", font_size="18sp", bold=True, color=VERT_FONCE,
                                   size_hint=(1, None), height=dp(0))
        self.carte.add_widget(self.score2_label)
        self.message_label = paragraphe_repliable("", taille="16sp", couleur=TEXTE, alignement="center")
        self.carte.add_widget(self.message_label)
        self.record_label = Label(text="", font_size="13.5sp", color=TEXTE_SECONDAIRE,
                                   size_hint=(1, None), height=dp(20))
        self.carte.add_widget(self.record_label)
        corps.add_widget(self.carte)

        self.carte_xp = Carte(orientation="vertical", padding=[20, 16, 20, 16], spacing=6,
                               size_hint=(1, None))
        self.carte_xp.bind(minimum_height=self.carte_xp.setter("height"))
        self.xp_label = paragraphe_repliable("", taille="15sp", couleur=VERT_FONCE, gras=True,
                                              alignement="center")
        self.carte_xp.add_widget(self.xp_label)
        corps.add_widget(self.carte_xp)

        self.carte_badges = Carte(orientation="vertical", padding=[18, 14, 18, 14], spacing=6,
                                   size_hint=(1, None), height=dp(0))
        corps.add_widget(self.carte_badges)

        btn_rejouer = BoutonArrondi(text="Rejouer cette catégorie", couleur=VERT,
                                     font_size="17sp", size_hint=(1, None), height=dp(54))
        btn_rejouer.bind(on_release=self.rejouer)
        corps.add_widget(btn_rejouer)

        btn_menu = BoutonContour(text="Menu principal", couleur=VERT_FONCE,
                                  font_size="17sp", size_hint=(1, None), height=dp(54))
        btn_menu.bind(on_release=self.aller_au_menu)
        corps.add_widget(btn_menu)

        scroll.add_widget(corps)
        racine.add_widget(scroll)
        self.add_widget(racine)

    def maj(self, nouveaux_badges, xp_gagne):
        app = App.get_running_app()
        total = len(app.quiz_questions)
        pourcentage = round((app.score / total) * 100, 1) if total else 0

        if app.game_mode == "duo":
            self.score_label.text = "{} : {}/{}".format(app.data["name"], app.score, total)
            self.score2_label.height = dp(34)
            self.score2_label.text = "{} : {}/{}".format(app.player2_name, app.score2, total)
        else:
            self.score_label.text = "{} : {}/{} ({}%)".format(app.data["name"], app.score, total, pourcentage)
            self.score2_label.height = 0
            self.score2_label.text = ""

        self.score_label.color = couleur_resultat(pourcentage)
        self.message_label.text = message_resultat(pourcentage)

        if pourcentage > app.data["record"]:
            app.data["record"] = pourcentage
            self.record_label.text = "🎉 Nouveau record personnel : {}% !".format(pourcentage)
        else:
            self.record_label.text = "Ton meilleur score reste : {}%".format(app.data["record"])

        self.xp_label.text = "✨ +{} XP   •   Niveau {} ({} XP au total)".format(
            xp_gagne, app.data["level"], app.data["xp"])

        self.carte_badges.clear_widgets()
        if nouveaux_badges:
            self.carte_badges.height = dp(40 + 34 * len(nouveaux_badges))
            titre = Label(text="🏆 Nouveau(x) badge(s) débloqué(s) !", font_size="14.5sp",
                          bold=True, color=VERT_FONCE, size_hint=(1, None), height=dp(28))
            self.carte_badges.add_widget(titre)
            toutes = {b["id"]: b for b in toutes_les_badges()}
            for bid in nouveaux_badges:
                b = toutes.get(bid)
                if not b:
                    continue
                lbl = Label(text="{}  {}".format(b["icone"], b["nom"]), font_size="14sp",
                            color=TEXTE, size_hint=(1, None), height=dp(26))
                self.carte_badges.add_widget(lbl)
        else:
            self.carte_badges.height = 0

    def rejouer(self, instance):
        app = App.get_running_app()
        app.demarrer_quiz(app.current_categorie, app.game_mode)

    def aller_au_menu(self, instance):
        self.manager.get_screen("menu").maj_accueil()
        self.manager.current = "menu"


class HistoireBeninScreen(Screen):
    """Écran de lecture : le récit complet de l'histoire du Bénin."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        racine = BoxLayout(orientation="vertical")
        self.add_widget(racine)

        en_tete = EnTete(titre="L'Histoire du Bénin", on_back=self.retour_menu)
        racine.add_widget(en_tete)

        scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        contenu = BoxLayout(orientation="vertical", padding=[22, 18, 22, 30], spacing=18,
                             size_hint_y=None)
        contenu.bind(minimum_height=contenu.setter("height"))

        intro = paragraphe_repliable(
            "Des royaumes précoloniaux à la République du Bénin d'aujourd'hui : "
            "voici le récit complet de l'histoire du pays.",
            taille="14sp", couleur=TEXTE_SECONDAIRE,
        )
        contenu.add_widget(intro)

        for titre, texte in HISTOIRE_BENIN:
            carte = Carte(orientation="vertical", padding=[18, 16, 18, 16], spacing=8,
                           size_hint_y=None)
            carte.bind(minimum_height=carte.setter("height"))

            lbl_titre = paragraphe_repliable(titre, taille="17sp", couleur=VERT_FONCE, gras=True)
            carte.add_widget(lbl_titre)

            lbl_texte = paragraphe_repliable(texte, taille="14.5sp", couleur=TEXTE)
            carte.add_widget(lbl_texte)

            contenu.add_widget(carte)

        note = paragraphe_repliable(
            "Contenu vérifié à partir de sources publiques (Wikipédia, presse "
            "béninoise et internationale).",
            taille="12sp", couleur=TEXTE_SECONDAIRE,
        )
        contenu.add_widget(note)

        scroll.add_widget(contenu)
        racine.add_widget(scroll)

    def retour_menu(self, instance):
        self.manager.current = "menu"


class StatsScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        racine = BoxLayout(orientation="vertical")
        self.en_tete = EnTete(titre="Mes statistiques", on_back=self.retour_menu)
        racine.add_widget(self.en_tete)

        self.scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        self.contenu = BoxLayout(orientation="vertical", padding=[22, 18, 22, 26], spacing=16,
                                  size_hint_y=None)
        self.contenu.bind(minimum_height=self.contenu.setter("height"))
        self.scroll.add_widget(self.contenu)
        racine.add_widget(self.scroll)
        self.add_widget(racine)

    def on_pre_enter(self):
        app = App.get_running_app()
        d = app.data
        self.contenu.clear_widgets()

        carte1 = Carte(orientation="vertical", padding=[20, 18, 20, 18], spacing=8,
                        size_hint_y=None, height=dp(120))
        carte1.add_widget(Label(text="Niveau {}".format(d["level"]), font_size="20sp", bold=True,
                                 color=VERT_FONCE, size_hint=(1, None), height=dp(30)))
        barre = BarreProgression(couleur=JAUNE, size_hint=(1, None), height=dp(16))
        barre.definir_ratio((d["xp"] % 1000) / 1000.0)
        carte1.add_widget(barre)
        carte1.add_widget(Label(text="{} XP au total".format(d["xp"]), font_size="13.5sp",
                                 color=TEXTE_SECONDAIRE, size_hint=(1, None), height=dp(22)))
        self.contenu.add_widget(carte1)

        total = d["stats"]["total"]
        correct = d["stats"]["correct"]
        wrong = d["stats"]["wrong"]
        reussite = round((correct / (correct + wrong)) * 100, 1) if (correct + wrong) else 0

        lignes = [
            ("Quiz joués", str(total)),
            ("Bonnes réponses", str(correct)),
            ("Mauvaises réponses", str(wrong)),
            ("Taux de réussite global", "{}%".format(reussite)),
            ("Record personnel", "{}%".format(d["record"])),
            ("Meilleure série de quiz parfaits", str(d["meilleure_serie"])),
            ("Série actuelle", str(d["streak"])),
            ("Badges débloqués", "{}/{}".format(len(d["badges"]), len(toutes_les_badges()))),
        ]
        carte2 = Carte(orientation="vertical", padding=[20, 16, 20, 16], spacing=8,
                        size_hint_y=None)
        carte2.bind(minimum_height=carte2.setter("height"))
        for nom, valeur in lignes:
            ligne = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(28))
            ligne.add_widget(Label(text=nom, font_size="14sp", color=TEXTE_SECONDAIRE, halign="left"))
            lbl_val = Label(text=valeur, font_size="14sp", bold=True, color=TEXTE, halign="right")
            ligne.add_widget(lbl_val)
            carte2.add_widget(ligne)
        self.contenu.add_widget(carte2)

        titre_cat = Label(text="Meilleurs scores par catégorie", font_size="15sp", bold=True,
                           color=TEXTE_SECONDAIRE, size_hint=(1, None), height=dp(26))
        self.contenu.add_widget(titre_cat)

        carte3 = Carte(orientation="vertical", padding=[20, 14, 20, 14], spacing=6,
                        size_hint_y=None)
        carte3.bind(minimum_height=carte3.setter("height"))
        cles = sorted(QUESTIONS.keys(), key=lambda c: int(c))
        for cle in cles:
            cat = QUESTIONS[cle]
            score = d["best_scores"].get(cle, 0)
            ligne = BoxLayout(orientation="horizontal", size_hint=(1, None), height=dp(28))
            ligne.add_widget(Label(text="{} {}".format(cat["icone"], cat["nom"]), font_size="13.5sp",
                                    color=TEXTE, halign="left"))
            ligne.add_widget(Label(text="{}%".format(score), font_size="13.5sp", bold=True,
                                    color=VERT_FONCE if score >= 70 else TEXTE_SECONDAIRE, halign="right"))
            carte3.add_widget(ligne)
        self.contenu.add_widget(carte3)

    def retour_menu(self, instance):
        self.manager.current = "menu"


class BadgesScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        racine = BoxLayout(orientation="vertical")
        self.en_tete = EnTete(titre="Mes badges", on_back=self.retour_menu)
        racine.add_widget(self.en_tete)

        self.scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        self.contenu = BoxLayout(orientation="vertical", padding=[18, 16, 18, 22], spacing=14,
                                  size_hint_y=None)
        self.contenu.bind(minimum_height=self.contenu.setter("height"))

        self.compteur = Label(text="", font_size="14sp", bold=True, color=VERT_FONCE,
                               size_hint=(1, None), height=dp(28))
        self.contenu.add_widget(self.compteur)

        self.grille = GridLayout(cols=2, spacing=12, size_hint=(1, None))
        self.grille.bind(minimum_height=self.grille.setter("height"))
        self.contenu.add_widget(self.grille)

        self.scroll.add_widget(self.contenu)
        racine.add_widget(self.scroll)
        self.add_widget(racine)

    def on_pre_enter(self):
        app = App.get_running_app()
        debloques = set(app.data["badges"])
        self.grille.clear_widgets()

        self.compteur.text = "{} badge(s) débloqué(s) sur {}".format(
            len(debloques), len(toutes_les_badges()))

        for b in toutes_les_badges():
            obtenu = b["id"] in debloques
            carte = Carte(orientation="vertical", padding=[12, 12, 12, 12], spacing=4,
                           size_hint=(1, None))
            carte.bind(minimum_height=carte.setter("height"))
            if obtenu:
                carte.definir_teinte(TEINTE_CORRECT)
            icone_couleur = TEXTE if obtenu else TEXTE_SECONDAIRE
            lbl_icone = Label(text=b["icone"] if obtenu else "🔒", font_size="28sp",
                               color=icone_couleur, size_hint=(1, None), height=dp(40))
            carte.add_widget(lbl_icone)
            lbl_nom = paragraphe_repliable(b["nom"], taille="13sp", gras=True,
                                            couleur=VERT_FONCE if obtenu else TEXTE_SECONDAIRE,
                                            alignement="center")
            carte.add_widget(lbl_nom)
            lbl_desc = paragraphe_repliable(b["description"], taille="10.5sp",
                                             couleur=TEXTE_SECONDAIRE, alignement="center")
            carte.add_widget(lbl_desc)
            self.grille.add_widget(carte)

    def retour_menu(self, instance):
        self.manager.current = "menu"


class ProfilScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        racine = BoxLayout(orientation="vertical")
        self.en_tete = EnTete(titre="Mon profil", on_back=self.retour_menu)
        racine.add_widget(self.en_tete)

        corps = BoxLayout(orientation="vertical", padding=[26, 24, 26, 24], spacing=16)

        ancre = AnchorLayout(anchor_x="center", size_hint=(1, 0.18))
        ancre.add_widget(DrapeauBenin(size_hint=(None, None), size=(dp(90), dp(60))))
        corps.add_widget(ancre)

        carte = Carte(orientation="vertical", padding=[22, 18, 22, 18], spacing=12, size_hint=(1, 0.42))
        carte.add_widget(Label(text="Nom du joueur", font_size="13sp", color=TEXTE_SECONDAIRE,
                                size_hint=(1, 0.2)))
        self.name_input = TextInput(
            multiline=False, font_size="18sp", background_color=(1, 1, 1, 1),
            foreground_color=TEXTE, cursor_color=VERT, padding=[12, 12, 12, 12],
            size_hint=(1, 0.35),
        )
        carte.add_widget(self.name_input)
        btn = BoutonArrondi(text="Enregistrer", couleur=VERT, font_size="15sp", size_hint=(1, 0.3))
        btn.bind(on_release=self.enregistrer)
        carte.add_widget(btn)
        corps.add_widget(carte)

        self.carte_infos = Carte(orientation="vertical", padding=[22, 18, 22, 18], spacing=6,
                                  size_hint=(1, 0.3))
        corps.add_widget(self.carte_infos)

        corps.add_widget(Widget(size_hint=(1, 0.1)))
        racine.add_widget(corps)
        self.add_widget(racine)

    def on_pre_enter(self):
        app = App.get_running_app()
        d = app.data
        self.name_input.text = d["name"]
        self.carte_infos.clear_widgets()
        self.carte_infos.add_widget(Label(
            text="Niveau {} • {} XP".format(d["level"], d["xp"]), font_size="15sp", bold=True,
            color=VERT_FONCE, size_hint=(1, 0.34)))
        self.carte_infos.add_widget(Label(
            text="{} quiz joués au total".format(d["stats"]["total"]), font_size="13.5sp",
            color=TEXTE, size_hint=(1, 0.33)))
        self.carte_infos.add_widget(Label(
            text="{} badge(s) débloqué(s) sur {}".format(len(d["badges"]), len(toutes_les_badges())),
            font_size="13.5sp", color=TEXTE, size_hint=(1, 0.33)))

    def enregistrer(self, instance):
        app = App.get_running_app()
        nom = self.name_input.text.strip() or app.data["name"] or "Champion"
        app.data["name"] = nom
        DataManager.save(app.data)
        self.manager.get_screen("menu").maj_accueil()

    def retour_menu(self, instance):
        self.manager.current = "menu"


class ParametresScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        racine = BoxLayout(orientation="vertical")
        self.en_tete = EnTete(titre="Paramètres", on_back=self.retour_menu)
        racine.add_widget(self.en_tete)

        corps = BoxLayout(orientation="vertical", padding=[26, 24, 26, 24], spacing=16)

        carte = Carte(orientation="vertical", padding=[20, 16, 20, 16], spacing=10, size_hint=(1, 0.2))
        carte.add_widget(Label(text="Son", font_size="15sp", bold=True, color=TEXTE,
                                size_hint=(1, 0.4)))
        self.btn_son = BoutonContour(text="", couleur=VERT_FONCE, font_size="14sp", size_hint=(1, 0.6))
        self.btn_son.bind(on_release=self.basculer_son)
        carte.add_widget(self.btn_son)
        corps.add_widget(carte)

        self.btn_reset = BoutonContour(text="Réinitialiser mes statistiques", couleur=ROUGE,
                                        font_size="14.5sp", size_hint=(1, 0.16))
        self.btn_reset.bind(on_release=self.reinitialiser)
        corps.add_widget(self.btn_reset)
        self._confirmation_reset = False

        corps.add_widget(Widget(size_hint=(1, 0.5)))
        racine.add_widget(corps)
        self.add_widget(racine)

    def on_pre_enter(self):
        app = App.get_running_app()
        self._maj_bouton_son(app.data["son"])
        self._confirmation_reset = False
        self.btn_reset.text = "Réinitialiser mes statistiques"

    def _maj_bouton_son(self, actif):
        self.btn_son.text = "🔊 Son activé" if actif else "🔇 Son désactivé"

    def basculer_son(self, instance):
        app = App.get_running_app()
        app.data["son"] = not app.data["son"]
        DataManager.save(app.data)
        self._maj_bouton_son(app.data["son"])

    def reinitialiser(self, instance):
        if not self._confirmation_reset:
            self._confirmation_reset = True
            self.btn_reset.text = "Appuie encore pour confirmer"
            return
        app = App.get_running_app()
        nom = app.data["name"]
        son = app.data["son"]
        app.data = DataManager.defaut()
        app.data["name"] = nom
        app.data["son"] = son
        DataManager.save(app.data)
        self._confirmation_reset = False
        self.btn_reset.text = "Réinitialiser mes statistiques"

    def retour_menu(self, instance):
        self.manager.current = "menu"


class AProposScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        racine = BoxLayout(orientation="vertical")
        self.add_widget(racine)

        en_tete = EnTete(titre="À propos", on_back=self.retour_menu)
        racine.add_widget(en_tete)

        scroll = ScrollView(size_hint=(1, 1), do_scroll_x=False)
        corps = BoxLayout(orientation="vertical", padding=[28, 26, 28, 28], spacing=16,
                           size_hint_y=None)
        corps.bind(minimum_height=corps.setter("height"))

        ancre = AnchorLayout(anchor_x="center", size_hint=(1, None), height=dp(90))
        ancre.add_widget(DrapeauBenin(size_hint=(None, None), size=(dp(110), dp(74))))
        corps.add_widget(ancre)

        carte = Carte(orientation="vertical", padding=[24, 22, 24, 22], spacing=12, size_hint=(1, None))
        carte.bind(minimum_height=carte.setter("height"))

        titre = Label(text="Quiz Bénin Premium", font_size="22sp", bold=True, color=VERT_FONCE,
                       size_hint=(1, None), height=dp(34))
        carte.add_widget(titre)

        nb_questions_total = sum(len(c["questions"]) for c in QUESTIONS.values())
        description = paragraphe_repliable(
            "Une application complète pour découvrir et tester ses connaissances sur le Bénin : "
            "{} questions réparties en {} catégories (géographie, histoire, personnalités, faune et "
            "flore, économie, culture, politique, cuisine, arts et cinéma, football et sport), un "
            "système de niveaux et d'XP, plus de 20 badges à débloquer, quatre modes de jeu (Classique, "
            "Chrono, Survie, Duo) et un récit complet de l'histoire du Bénin.".format(
                nb_questions_total, len(QUESTIONS)),
            taille="14.5sp", couleur=TEXTE,
        )
        carte.add_widget(description)

        ligne_auteur = paragraphe_repliable(
            "Application développée par {}.\n{}".format(APP_AUTEUR, APP_DATE),
            taille="15.5sp", couleur=TEXTE, gras=True,
        )
        carte.add_widget(ligne_auteur)

        version = Label(text="Version {}".format(APP_VERSION), font_size="13sp",
                         color=TEXTE_SECONDAIRE, size_hint=(1, None), height=dp(22))
        carte.add_widget(version)

        sources = paragraphe_repliable(
            "Contenu vérifié à partir de sources publiques "
            "(Wikipédia, presse béninoise et internationale).",
            taille="11.5sp", couleur=TEXTE_SECONDAIRE,
        )
        carte.add_widget(sources)

        corps.add_widget(carte)
        scroll.add_widget(corps)
        racine.add_widget(scroll)

    def retour_menu(self, instance):
        self.manager.current = "menu"


# -------------------------------------------------
#  APPLICATION PRINCIPALE
# -------------------------------------------------

class QuizBeninApp(App):
    def build(self):
        self.title = "Quiz Bénin Premium"
        self.data = DataManager.load()

        self.pending_categorie = None
        self.current_categorie = None
        self.game_mode = "classique"
        self.quiz_questions = []
        self.quiz_index = 0
        self.score = 0
        self.score2 = 0
        self.turn = 1
        self.lives = 3
        self.temps_restant = 15
        self.player2_name = "Joueur 2"

        sm = ScreenManager(transition=SlideTransition())
        sm.add_widget(BienvenueScreen(name="bienvenue"))
        sm.add_widget(AccueilScreen(name="accueil"))
        sm.add_widget(MenuScreen(name="menu"))
        sm.add_widget(ModeSelectScreen(name="mode_select"))
        sm.add_widget(DuoSetupScreen(name="duo_setup"))
        sm.add_widget(QuizScreen(name="quiz"))
        sm.add_widget(ResultatScreen(name="resultat"))
        sm.add_widget(HistoireBeninScreen(name="histoire_benin"))
        sm.add_widget(StatsScreen(name="stats"))
        sm.add_widget(BadgesScreen(name="badges"))
        sm.add_widget(ProfilScreen(name="profil"))
        sm.add_widget(ParametresScreen(name="parametres"))
        sm.add_widget(AProposScreen(name="apropos"))
        sm.current = "bienvenue"
        return sm

    def demarrer_quiz(self, cle, mode="classique"):
        self.current_categorie = cle
        self.game_mode = mode

        if cle == "melange":
            toutes_questions = []
            for c in QUESTIONS:
                toutes_questions.extend(QUESTIONS[c]["questions"])
            n = min(10, len(toutes_questions))
            self.quiz_questions = random.sample(toutes_questions, n)
        else:
            qs = list(QUESTIONS[cle]["questions"])
            random.shuffle(qs)
            n = min(10, len(qs))
            self.quiz_questions = qs[:n]

        self.quiz_index = 0
        self.score = 0
        self.score2 = 0
        self.turn = 1
        self.lives = 3
        self.root.get_screen("quiz").afficher_question()
        self.root.current = "quiz"

    def terminer_quiz(self):
        d = self.data
        total = len(self.quiz_questions)
        score_principal = self.score
        pourcentage = round((score_principal / total) * 100, 1) if total else 0

        xp_gagne = score_principal * 20
        if pourcentage == 100:
            xp_gagne += 50
        d["xp"] += xp_gagne
        d["level"] = (d["xp"] // 1000) + 1

        d["stats"]["total"] += 1
        d["stats"]["correct"] += score_principal
        d["stats"]["wrong"] += max(0, total - score_principal)

        meilleur_actuel = d["best_scores"].get(self.current_categorie, 0)
        if self.current_categorie != "melange" and pourcentage > meilleur_actuel:
            d["best_scores"][self.current_categorie] = pourcentage

        if pourcentage == 100:
            d["streak"] += 1
            d["meilleure_serie"] = max(d["meilleure_serie"], d["streak"])
            if self.current_categorie != "melange" and self.current_categorie not in d["categories_parfaites"]:
                d["categories_parfaites"].append(self.current_categorie)
        else:
            d["streak"] = 0

        modes_reussis = set(d.get("modes_reussis", []))
        if self.game_mode == "survie" and self.lives > 0:
            modes_reussis.add("survie_ok")
        if self.game_mode == "chrono" and pourcentage == 100:
            modes_reussis.add("chrono_parfait")
        if self.game_mode == "duo":
            modes_reussis.add("duo")
        d["modes_reussis"] = list(modes_reussis)

        anciens_badges = set(d["badges"])
        nouveaux_badges_complets = recalculer_badges(d)
        d["badges"] = list(nouveaux_badges_complets)
        nouveaux = nouveaux_badges_complets - anciens_badges

        DataManager.save(d)

        self.root.get_screen("resultat").maj(nouveaux, xp_gagne)
        self.root.current = "resultat"


if __name__ == "__main__":
    QuizBeninApp().run()
