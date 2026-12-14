"""Projet POO : désintégration radioactive.

Auteur : ARROUCI Fouad (matricule 232331774616), USTHB.

Pour lancer le programme :   python desintegration.py
Aucune installation n'est nécessaire, Python 3 suffit.
"""

import math
import random
from abc import ABC, abstractmethod


class Isotope:
    """Un type de noyau radioactif, défini par sa demi-vie."""

    def __init__(self, nom, demi_vie, unite):
        self.nom = nom
        self.demi_vie = demi_vie  # passe par le contrôle de la propriété ci-dessous
        self.unite = unite

    @property
    def demi_vie(self):
        return self._demi_vie

    @demi_vie.setter
    def demi_vie(self, valeur):
        if valeur <= 0:
            raise ValueError("La demi-vie doit être plus grande que 0.")
        self._demi_vie = valeur

    @property
    def constante(self):
        """Constante radioactive : lambda = ln(2) / demi-vie."""
        return math.log(2) / self.demi_vie

    def probabilite(self, duree):
        """Chance qu'un noyau se désintègre pendant cette durée."""
        return 1 - math.exp(-self.constante * duree)

    def __str__(self):
        return f"{self.nom} (demi-vie : {self.demi_vie:g} {self.unite})"


class Noyau:
    """Un seul noyau : intact au départ, il se désintègre une seule fois."""

    def __init__(self):
        self._desintegre = False

    @property
    def desintegre(self):
        return self._desintegre

    def tenter(self, probabilite):
        """Tire au hasard : le noyau se désintègre ou reste intact."""
        if not self._desintegre and random.random() < probabilite:
            self._desintegre = True


class Echantillon(ABC):
    """Modèle général d'un groupe de noyaux du même isotope."""

    nom = "échantillon"

    def __init__(self, isotope, nombre_initial):
        if nombre_initial <= 0:
            raise ValueError("Il faut au moins un noyau.")
        self.isotope = isotope
        self.nombre_initial = nombre_initial
        self.temps = 0.0

    @abstractmethod
    def restants(self):
        """Nombre de noyaux pères encore intacts."""

    @abstractmethod
    def _evoluer(self, duree):
        """Fait vieillir l'échantillon pendant cette durée."""

    def avancer(self, duree):
        self._evoluer(duree)
        self.temps += duree

    def fils(self):
        """Chaque noyau père désintégré donne un noyau fils."""
        return self.nombre_initial - self.restants()


class EchantillonTheorique(Echantillon):
    """Suit la loi du cours : N(t) = N0 x exp(-lambda x t)."""

    nom = "théorie"

    def __init__(self, isotope, nombre_initial):
        super().__init__(isotope, nombre_initial)
        self._restants = float(nombre_initial)

    def restants(self):
        return self._restants

    def _evoluer(self, duree):
        self._restants *= math.exp(-self.isotope.constante * duree)


class EchantillonAleatoire(Echantillon):
    """Contient de vrais objets Noyau : chacun se désintègre au hasard."""

    nom = "simulation"

    def __init__(self, isotope, nombre_initial):
        super().__init__(isotope, nombre_initial)
        self._noyaux = [Noyau() for _ in range(nombre_initial)]

    def restants(self):
        return sum(1 for noyau in self._noyaux if not noyau.desintegre)

    def _evoluer(self, duree):
        probabilite = self.isotope.probabilite(duree)
        for noyau in self._noyaux:
            noyau.tenter(probabilite)


class Experience:
    """Fait avancer la théorie et la simulation ensemble, puis les compare."""

    def __init__(self, isotope, nombre_initial):
        self.isotope = isotope
        self.nombre_initial = nombre_initial
        self.theorie = EchantillonTheorique(isotope, nombre_initial)
        self.simulation = EchantillonAleatoire(isotope, nombre_initial)
        self.mesures = []  # une ligne par instant : (temps, théorie, simulation)

    def _noter(self):
        self.mesures.append(
            (self.theorie.temps, self.theorie.restants(), self.simulation.restants())
        )

    def lancer(self, nombre_demi_vies=5, pas_par_demi_vie=4):
        pas = self.isotope.demi_vie / pas_par_demi_vie
        self._noter()
        for _ in range(nombre_demi_vies * pas_par_demi_vie):
            # Polymorphisme : le même appel marche pour les deux échantillons.
            for echantillon in (self.theorie, self.simulation):
                echantillon.avancer(pas)
            self._noter()

    def demi_vie_mesuree(self):
        """Temps où la simulation passe sous la moitié des noyaux (ou None)."""
        moitie = self.nombre_initial / 2
        for (t0, _, n0), (t1, _, n1) in zip(self.mesures, self.mesures[1:]):
            if n1 <= moitie < n0:
                return t0 + (t1 - t0) * (n0 - moitie) / (n0 - n1)
        return None

    def rapport(self):
        """Tableau des résultats, à afficher après lancer()."""
        lignes = [
            f"{'Temps (' + self.isotope.unite + ')':>16} | {'Théorie':>10} | "
            f"{'Simulation':>10} | {'Fils créés':>10} | Noyaux restants",
        ]
        for temps, theorie, simulation in self.mesures:
            barre = "#" * round(40 * simulation / self.nombre_initial)
            lignes.append(
                f"{temps:16.2f} | {theorie:10.1f} | {simulation:10d} | "
                f"{self.nombre_initial - simulation:10d} | {barre}"
            )
        return "\n".join(lignes)


ISOTOPES = [
    Isotope("Iode 131", 8.02, "jours"),
    Isotope("Radon 222", 3.82, "jours"),
    Isotope("Cobalt 60", 5.27, "ans"),
    Isotope("Carbone 14", 5730, "ans"),
]


def lire_nombre(question):
    """Redemande tant que la réponse n'est pas un nombre."""
    while True:
        try:
            return float(input(question).replace(",", "."))
        except ValueError:
            print("Il faut écrire un nombre, par exemple 2.5")


def lire_entier(question, minimum, maximum):
    """Redemande tant que la réponse n'est pas un entier entre les deux limites."""
    while True:
        try:
            valeur = int(input(question))
        except ValueError:
            print("Il faut écrire un nombre entier.")
            continue
        if minimum <= valeur <= maximum:
            return valeur
        print(f"Il faut un nombre entre {minimum} et {maximum}.")


def choisir_isotope():
    print("Isotopes disponibles :")
    for numero, isotope in enumerate(ISOTOPES, start=1):
        print(f"  {numero}. {isotope}")
    autre = len(ISOTOPES) + 1
    print(f"  {autre}. Autre isotope (nom et demi-vie à donner)")
    choix = lire_entier(f"Choix (1 à {autre}) : ", 1, autre)
    if choix < autre:
        return ISOTOPES[choix - 1]
    nom = input("Nom de l'isotope : ").strip() or "Isotope"
    unite = input("Unité de temps (par exemple jours) : ").strip() or "unités"
    while True:
        try:
            return Isotope(nom, lire_nombre(f"Demi-vie (en {unite}) : "), unite)
        except ValueError as erreur:
            print(f"Erreur : {erreur}")


def main():
    print("=== Désintégration radioactive ===")
    isotope = choisir_isotope()
    nombre = lire_entier("Nombre de noyaux au départ (par exemple 1000) : ", 1, 200000)
    duree = lire_entier("Nombre de demi-vies à simuler (par exemple 5) : ", 1, 10)

    experience = Experience(isotope, nombre)
    experience.lancer(duree)

    print(f"\n{isotope}, {nombre} noyaux au départ\n")
    print(experience.rapport())

    mesuree = experience.demi_vie_mesuree()
    print(f"\nDemi-vie réelle  : {isotope.demi_vie:g} {isotope.unite}")
    if mesuree is None:
        print("Demi-vie mesurée : la moitié des noyaux n'a pas été atteinte.")
    else:
        ecart = 100 * abs(mesuree - isotope.demi_vie) / isotope.demi_vie
        print(f"Demi-vie mesurée : {mesuree:.2f} {isotope.unite} (écart : {ecart:.1f} %)")
    print("Chaque lancement donne un résultat un peu différent : c'est le hasard.")


if __name__ == "__main__":
    main()
    try:
        input("\nAppuyez sur Entrée pour fermer.")
    except EOFError:
        pass
