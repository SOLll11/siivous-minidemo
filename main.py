__author__ = "Sakari Ollikainen"

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Optional
import streamlit as st


@dataclass
class tyontekija:
    tyo_id: str
    nimi: str
    poissa_paivina: list[date] = field(default_factory=list)
    tyotehtavat: list["tyotehtava"] = field(default_factory=list)



@dataclass
class tyotehtava:
    tehtava: str
    paikka: str
    pvm: date
    vapaa: bool = True
    tyontekija: Optional[tyontekija] = None



# usea apufunktio työntekijöiden ja tehävien poistamiseen ja lisäämiseen
def lisaa_tyontekija(tyontekijalista, tyo_id, nimi):
    uusi = tyontekija(tyo_id=tyo_id, nimi=nimi)
    tyontekijalista.append(uusi)
    return uusi

def poista_tyontekija(tyontekijalista, tehtavalista, poistettava):
    for tehtava in tehtavalista:
        if tehtava.tyontekija == poistettava:
            tehtava.tyontekija = None
            tehtava.vapaa = True

    if poistettava in tyontekijalista:
        tyontekijalista.remove(poistettava)
        return True, f"Työntekijä {poistettava.nimi} ({poistettava.tyo_id}) poistettiin ja hänen vuoronsa vapautettiin."

    return False, "Työntekijää ei löytynyt."

def lisaa_tyotehtava(tehtavalista,tehtava,paikka,pvm,vapaa=True,tekija=None):
    if tekija is not None:
        vapaa = False
    uusi = tyotehtava(
        tehtava=tehtava,
        paikka=paikka,
        pvm=pvm,
        vapaa=vapaa,
        tyontekija=tekija,
    )
    tehtavalista.append(uusi)
    if tekija is not None and uusi not in tekija.tyotehtavat:
        tekija.tyotehtavat.append(uusi)
    return uusi

def poista_tyotehtava(tyontekijalista, tehtavalista, poistettava_vuoro):
    for t in tyontekijalista:
        if poistettava_vuoro in t.tyotehtavat:
            t.tyotehtavat.remove(poistettava_vuoro)

    if poistettava_vuoro in tehtavalista:
        tehtavalista.remove(poistettava_vuoro)
        return True, f"Työvuoro '{poistettava_vuoro.tehtava}' ({poistettava_vuoro.paikka}, {poistettava_vuoro.pvm}) poistettiin."

    return False, "Työvuoroa ei löytynyt."

def loyda_vapaat(tehtavalista):
    return [t for t in tehtavalista if t.vapaa and t.tyontekija is None]



def on_vapaana_paivana(tekija: tyontekija, pvm: date) -> bool:
    return pvm not in tekija.poissa_paivina

def lisaa_poissaolopaiva(tekija, pvm: date):
    if pvm not in tekija.poissa_paivina:
        tekija.poissa_paivina.append(pvm)
        tekija.poissa_paivina.sort()

def lisaa_poissaolovali(tekija: tyontekija, alku: date, loppu: date):
    if loppu < alku:
        raise ValueError("Loppupäivä ei voi olla ennen alkupäivää.")
    lisatyt = []
    nykyinen = alku
    while nykyinen <= loppu:
        if nykyinen not in tekija.poissa_paivina:
            tekija.poissa_paivina.append(nykyinen)
            lisatyt.append(nykyinen)
        nykyinen += timedelta(days=1)
    tekija.poissa_paivina.sort()

    if lisatyt:
        return (
            f"Vahvistus: merkittiin {len(lisatyt)} uutta poissaolopäivää henkilölle "
            f"{tekija.nimi} ({alku} – {loppu})."
        )
    return (
        f"Vahvistus: aikavälin {alku} – {loppu} poissaolopäivät oli jo merkitty "
        f"henkilölle {tekija.nimi}."
    )

def maarita_vuoro(tehtava: tyotehtava, tekija: tyontekija) -> tuple[bool, str]:
    if not on_vapaana_paivana(tekija, tehtava.pvm):
        return False, f"Poikkeustilanne: {tekija.nimi} on poissa {tehtava.pvm}. Vuoroa ei voitu määrätä."

    if not tehtava.vapaa or tehtava.tyontekija is not None:
        return False, "Vuoro on jo varattu toiselle työntekijälle."

    tehtava.tyontekija = tekija
    tehtava.vapaa = False
    if tehtava not in tekija.tyotehtavat:
        tekija.tyotehtavat.append(tehtava)
    return True, f"Vuoro '{tehtava.tehtava}' ({tehtava.paikka}) määritettiin henkilölle {tekija.nimi}."

def alusta_demodata():
    tyontekijat_lista = []
    tehtavat_lista = []

    t1 = lisaa_tyontekija(tyontekijat_lista, "S01", "Aino Virtanen")
    t2 = lisaa_tyontekija(tyontekijat_lista, "S02", "Mikko Koskinen")
    t3 = lisaa_tyontekija(tyontekijat_lista, "S03", "Sara Nieminen")
    t4 = lisaa_tyontekija(tyontekijat_lista, "S04", "Joonas Heikkinen")
    t5 = lisaa_tyontekija(tyontekijat_lista, "S05", "Emilia Laine")
    t6 = lisaa_tyontekija(tyontekijat_lista, "S06", "Oskari Mäkelä")

    lisaa_poissaolopaiva(t1, date(2026, 12, 1))

    lisaa_tyotehtava(tehtavat_lista, "Toimistosiivous", "Keskustori 4", date(2026, 12, 1), vapaa=True)
    lisaa_tyotehtava(tehtavat_lista, "Porrassiivous", "Hämeenkatu 12", date(2026, 12, 1), vapaa=True)
    lisaa_tyotehtava(tehtavat_lista, "Myymäläsiivous", "Ratinan rantatie 1", date(2026, 12, 2), tekija=t2)

    return tyontekijat_lista, tehtavat_lista

def main():
    """Käynnistää ja renderöi siivousvuorojen toiminnanohjauksen Streamlit-käyttöliittymän.

        Alustaa sovelluksen istuntotilan (työntekijät ja työtehtävät) sekä tarjoaa
        näkymät vapaiden vuorojen jakamiseen, poissaolojen kirjaamiseen, henkilöstön
        ja työvuorojen hallintaan sekä ajantasaisen tilanteen tarkasteluun.
    """
    st.set_page_config(page_title="Siivousvuorojen minidemo", layout="wide")
    st.title("Siivousvuorojen toiminnanohjaus — Minidemo")
    st.caption(
        "Kuvitteellinen demoympäristö vuorosuunnitteluun ja poissaolojen tarkistukseen."
    )

    if "tyontekijat" not in st.session_state or "tehtavat" not in st.session_state:
        t_lista, v_lista = alusta_demodata()
        st.session_state.tyontekijat = t_lista
        st.session_state.tehtavat = v_lista

    tyontekijat = st.session_state.tyontekijat
    tehtavat = st.session_state.tehtavat
    tekija_map = {t.tyo_id: t for t in tyontekijat}

    st.subheader("Määritä vapaa vuoro työntekijälle")
    vapaat = loyda_vapaat(tehtavat)

    if vapaat and tyontekijat:
        valittu_vuoro = st.selectbox(
            "Valitse vapaa työtehtävä",
            vapaat,
            key="valittu_vapaa_vuoro",
            format_func=lambda v: f"{v.pvm} — {v.tehtava} ({v.paikka})",
        )
        valittu_tekija_id = st.selectbox(
            "Valitse työntekijä",
            list(tekija_map.keys()),
            key="valittu_vuoro_tekija_id",
            format_func=lambda tid: f"{tid} — {tekija_map[tid].nimi}",
        )

        if st.button("Määritä vuoro"):
            kohde_tekija = tekija_map.get(valittu_tekija_id)
            if kohde_tekija is None:
                st.error("Valittua työntekijää ei löytynyt.")
            else:
                ok, viesti = maarita_vuoro(valittu_vuoro, kohde_tekija)
                if ok:
                    st.session_state["toiminto_vahvistus"] = viesti
                    st.rerun()
                else:
                    st.warning(viesti)
    else:
        st.info("Ei vapaita työtehtäviä tai työntekijöitä tällä hetkellä.")

    st.subheader("Poissaolojen kirjaus")
    if tyontekijat:
        col1, col2, col3 = st.columns(3)
        with col1:
            valittu_poissa_id = st.selectbox(
                "Työntekijä poissaoloon",
                list(tekija_map.keys()),
                key="poissa_tekija_id",
                format_func=lambda tid: f"{tid} — {tekija_map[tid].nimi}",
            )
        with col2:
            alku = st.date_input("Alkupäivä", value=date(2026, 12, 1), key="poissa_alku")
        with col3:
            loppu = st.date_input("Loppupäivä", value=date(2026, 12, 1), key="poissa_loppu")

        if st.button("Merkitse poissaolo"):
            kohde = tekija_map.get(valittu_poissa_id)
            if kohde is None:
                st.error("Valittua työntekijää ei löytynyt.")
            else:
                try:
                    viesti = lisaa_poissaolovali(kohde, alku, loppu)
                    st.session_state["toiminto_vahvistus"] = viesti
                    st.rerun()
                except ValueError as e:
                    st.error(str(e))
    else:
        st.info("Ei työntekijöitä poissaolojen kirjaukseen.")

    st.subheader("Työntekijöiden hallinta")
    col_lisaa, col_poista = st.columns(2)

    with col_lisaa:
        st.write("**Lisää uusi työntekijä**")
        uusi_id = st.text_input("Työntekijä-ID", placeholder="esim. S07")
        uusi_nimi = st.text_input("Nimi", placeholder="esim. Leo Lahtinen")

        if st.button("Lisää työntekijä"):
            id_siisti = uusi_id.strip()
            nimi_siisti = uusi_nimi.strip()
            if not id_siisti or not nimi_siisti:
                st.warning("Anna sekä työntekijä-ID että nimi.")
            elif any(t.tyo_id == id_siisti for t in tyontekijat):
                st.warning(f"Työntekijä-ID '{id_siisti}' on jo käytössä.")
            else:
                uusi = lisaa_tyontekija(tyontekijat, id_siisti, nimi_siisti)
                st.session_state["toiminto_vahvistus"] = (
                    f"Lisättiin työntekijä {uusi.nimi} ({uusi.tyo_id})."
                )
                st.rerun()

    with col_poista:
        st.write("**Poista työntekijä**")
        if tyontekijat:
            poistettava_id = st.selectbox(
                "Valitse poistettava työntekijä",
                list(tekija_map.keys()),
                key="poistettava_tyontekija_id",
                format_func=lambda tid: f"{tid} — {tekija_map[tid].nimi}",
            )
            if st.button("Poista työntekijä"):
                poistettava = tekija_map.get(poistettava_id)
                if poistettava is None:
                    st.warning("Työntekijää ei löytynyt.")
                else:
                    ok, viesti = poista_tyontekija(tyontekijat, tehtavat, poistettava)
                    if ok:
                        st.session_state["toiminto_vahvistus"] = viesti
                        st.rerun()
                    else:
                        st.warning(viesti)
        else:
            st.info("Ei työntekijöitä poistettavaksi.")

    st.subheader("Työvuorojen hallinta")
    col_lisaa_v, col_poista_v = st.columns(2)

    with col_lisaa_v:
        st.write("**Lisää uusi työvuoro**")
        uusi_tehtava = st.text_input("Tehtäväkuvaus", placeholder="esim. Toimistosiivous")
        uusi_paikka = st.text_input("Paikka", placeholder="esim. Hämeenkatu 36")
        uusi_pvm = st.date_input("Päivämäärä", value=date(2026, 12, 1), key="uusi_vuoro_pvm")

        if st.button("Lisää työvuoro"):
            tehtava_siisti = uusi_tehtava.strip()
            paikka_siisti = uusi_paikka.strip()
            if not tehtava_siisti or not paikka_siisti:
                st.warning("Anna sekä tehtävä että paikka.")
            else:
                uusi = lisaa_tyotehtava(
                    tehtavat,
                    tehtava_siisti,
                    paikka_siisti,
                    uusi_pvm,
                    vapaa=True,
                )
                st.session_state["toiminto_vahvistus"] = (
                    f"Lisättiin työvuoro '{uusi.tehtava}' ({uusi.paikka}, {uusi.pvm})."
                )
                st.rerun()

    with col_poista_v:
        st.write("**Poista työvuoro**")
        if tehtavat:
            poistettava_vuoro = st.selectbox(
                "Valitse poistettava työvuoro",
                tehtavat,
                key="poistettava_vuoro",
                format_func=lambda v: f"{v.pvm} — {v.tehtava} ({v.paikka})",
            )
            if st.button("Poista työvuoro"):
                ok, viesti = poista_tyotehtava(tyontekijat, tehtavat, poistettava_vuoro)
                if ok:
                    st.session_state["toiminto_vahvistus"] = viesti
                    st.rerun()
                else:
                    st.warning(viesti)
        else:
            st.info("Ei työvuoroja poistettavaksi.")

    st.subheader("Nykytila")
    if "toiminto_vahvistus" in st.session_state:
        st.success(st.session_state.pop("toiminto_vahvistus"))

    st.write("**Työntekijät ja poissaolot:**")
    for t in tyontekijat:
        poissa_str = (
            ", ".join(str(p) for p in t.poissa_paivina)
            if t.poissa_paivina
            else "Ei poissaoloja"
        )
        st.write(
            f"- {t.nimi} ({t.tyo_id}): {len(t.tyotehtavat)} vuoroa | Poissa: {poissa_str}"
        )

    st.write("**Työtehtävät:**")
    for v in tehtavat:
        tila = (
            "Vapaa"
            if v.vapaa
            else f"Varattu ({v.tyontekija.nimi if v.tyontekija else '-'})"
        )
        st.write(f"- {v.pvm} | {v.tehtava} | {v.paikka} | {tila}")


if __name__ == "__main__":
    main()


