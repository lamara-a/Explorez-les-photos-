import os
from kivy.uix.behaviors import ButtonBehavior
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDRaisedButton
from kivymd.uix.card import MDCard
from kivymd.uix.filemanager import MDFileManager
from kivymd.uix.fitimage import FitImage
from kivymd.uix.floatlayout import MDFloatLayout
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.gridlayout import MDGridLayout
import sys  # manquait : sans lui, "Quitter" plante
from kivy.uix.carousel import Carousel
from kivy.uix.image import AsyncImage
from kivymd.uix.button import MDRaisedButton, MDIconButton
from kivy.utils import platform


class ImagePleinEcran(ButtonBehavior, AsyncImage):
    pass
class ImageCliquable(ButtonBehavior, FitImage):
    pass


class Example(MDApp):
    carte = None
    def on_start(self):
        if platform == "android":
            self.demander_acces()

    def demander_acces(self):
        from jnius import autoclass
        version = autoclass("android.os.Build$VERSION")

        if version.SDK_INT < 30:  # Android 10 et moins
            from android.permissions import request_permissions, Permission
            request_permissions([
                Permission.READ_EXTERNAL_STORAGE,
                Permission.WRITE_EXTERNAL_STORAGE,
            ])
            return

        Environment = autoclass("android.os.Environment")
        if not Environment.isExternalStorageManager():
            Intent = autoclass("android.content.Intent")
            Settings = autoclass("android.provider.Settings")
            Uri = autoclass("android.net.Uri")
            activite = autoclass("org.kivy.android.PythonActivity").mActivity
            intent = Intent(
                Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION,
                Uri.parse("package:" + activite.getPackageName()),
            )
            activite.startActivity(intent)

    def build(self):
        self.theme_cls.theme_style = "Dark"

        self.file_manager = MDFileManager(
            exit_manager=self.fermer_manager,
            select_path=self.choisir_dossier,
            selector="any",  # on sélectionne un dossier
        )

        racine = MDFloatLayout()
        scroll=MDScrollView()

        self.boite = MDGridLayout(
            #orientation="vertical",
            cols=3,
            padding="8dp",
            spacing="8dp",
            adaptive_height=True,
        )
       # scroll = MDScrollView(pos_hint={"top": .9}, size_hint=(1, .9))
        scroll.add_widget(self.boite)
        racine.add_widget(scroll)

        racine.add_widget(
            MDRaisedButton(
                text="Choisir un dossier",
                size_hint=(.45, None),
                pos_hint={"center_x": .75, "top": .98},
                on_release=self.ouvrir_manager,
            )
        )
        racine.add_widget(MDFloatLayout(
            MDRaisedButton(
                text="Quitter",
                size_hint=(.45, None),
                pos_hint={"center_x": .27, "top": .98},
                on_release=self.quitter,
            )
        ))
        return racine

    def ouvrir_manager(self, *args):
        # Dossier de départ (Android) ; adapte si besoin
        self.file_manager.show("/storage/emulated/0")

    def fermer_manager(self, *args):
        self.file_manager.close()

    def choisir_dossier(self, chemin):
        if os.path.isfile(chemin):  # on a touché une image
            chemin = os.path.dirname(chemin)
        self.file_manager.close()
        self.charger_images(chemin)
    def charger_images(self, dossier):
        self.boite.clear_widgets()
        extensions = (".jpg", ".jpeg", ".png", ".webp")

        self.images = [
            os.path.join(dossier, nom)
            for nom in sorted(os.listdir(dossier))
            if nom.lower().endswith(extensions)
        ]

        for i, chemin in enumerate(self.images):
            img = ImageCliquable(
                source=chemin,
                size_hint_y=None,
                height="150dp",
                radius=[20, 20, 20, 20],
            )
            img.bind(on_release=lambda inst, i=i: self.photo(i))
            self.boite.add_widget(img)

    def photo(self, index):
        if self.carte:
            return
        self.carte = MDCard(
            size_hint=(1, 0.60),
            pos_hint={"center_x": 0.5, "center_y": 0.5},
            elevation=4,
            radius=[36],
        )
        contenu = MDFloatLayout()

        carousel = Carousel(
            direction="right",
            loop=False,
            pos_hint={"x": 0, "y": 0},  # collé à la carte, donc photo centrée
        )
        diapos = []
        for _ in self.images:
            img = ImagePleinEcran(fit_mode="contain")
            img.bind(on_release=self.fermer_carte)
            carousel.add_widget(img)
            diapos.append(img)

        # Ne charge que l'image affichée et ses deux voisines
        def charger(*args):
            for j, img in enumerate(diapos):
                proche = abs(j - carousel.index) <= 1
                img.source = self.images[j] if proche else ""

        carousel.bind(index=charger)
        carousel.index = index
        charger()
        contenu.add_widget(carousel)

        contenu.add_widget(MDIconButton(
            icon="chevron-left",
            icon_size="48dp",
            pos_hint={"x": 0, "center_y": 0.5},
            on_release=lambda x: carousel.load_previous(),
        ))
        contenu.add_widget(MDIconButton(
            icon="chevron-right",
            icon_size="48dp",
            pos_hint={"right": 1, "center_y": 0.5},
            on_release=lambda x: carousel.load_next(),
        ))

        self.carte.add_widget(contenu)
        self.root.add_widget(self.carte)

    def fermer_carte(self, *args):
        if self.carte:
            self.root.remove_widget(self.carte)
            self.carte = None
    def quitter(self, *args):
        sys.exit()



Example().run()
