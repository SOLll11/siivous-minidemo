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


kaikki_tyontekijat: list[tyontekija] = []
kaikki_tyotehtavat: list[tyotehtava] = []


def lisaa_tyontekija(tyo_id, nimi):
    uusi = tyontekija(tyo_id=tyo_id, nimi=nimi)
    kaikki_tyontekijat.append(uusi)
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

def lisaa_tyotehtava(tehtava, paikka, pvm, vapaa: bool = True, tekija: Optional[tyontekija] = None):

    if tekija is not None:
        vapaa = False
    uusi = tyotehtava(tehtava=tehtava, paikka=paikka, pvm=pvm, vapaa=vapaa,
                      tyontekija=tekija)
    kaikki_tyotehtavat.append(uusi)
    if tekija is not None:
        tekija.tyotehtavat.append(uusi)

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

def poissa_tanaan(pvm: date):
    return [t for t in kaikki_tyontekijat if pvm in t.poissa_paivina]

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
    kaikki_tyontekijat.clear()
    kaikki_tyotehtavat.clear()

    t1 = lisaa_tyontekija("S01", "Aino Virtanen")
    t2 = lisaa_tyontekija("S02", "Mikko Koskinen")
    t3 = lisaa_tyontekija("S03", "Sara Nieminen")
    t4 = lisaa_tyontekija("S04", "Joonas Heikkinen")
    t5 = lisaa_tyontekija("S05", "Emilia Laine")
    t6 = lisaa_tyontekija("S06", "Oskari Mäkelä")

    lisaa_poissaolopaiva(t1, date(2026, 12, 1))

    lisaa_tyotehtava("Toimistosiivous", "Keskustori 4", date(2026, 12, 1),
                     vapaa=True)
    lisaa_tyotehtava("Porrassiivous", "Hämeenkatu 12", date(2026, 12, 1),
                     vapaa=True)
    lisaa_tyotehtava("Myymäläsiivous", "Ratinan rantatie 1", date(2026, 12, 2),
                     tekija=t2)
    return kaikki_tyontekijat, kaikki_tyotehtavat

def main():
    st.set_page_config(page_title="Siivousvuorojen minidemo", layout="wide")
    st.title("Siivousvuorojen toiminnanohjaus — Minidemo")
    st.caption(
        "Kuvitteellinen demoympäristö vuorosuunnitteluun ja poissaolojen tarkistukseen.")

    if "tyontekijat" not in st.session_state or "tehtavat" not in st.session_state:
        t_lista, v_lista = alusta_demodata()
        st.session_state.tyontekijat = t_lista
        st.session_state.tehtavat = v_lista

    tyontekijat = st.session_state.tyontekijat
    tehtavat = st.session_state.tehtavat

    st.subheader("Määritä vapaa vuoro työntekijälle")
    vapaat = loyda_vapaat(tehtavat)

    if vapaat:
        valittu_vuoro = st.selectbox(
            "Valitse vapaa työtehtävä",
            vapaat,
            format_func=lambda v: f"{v.pvm} — {v.tehtava} ({v.paikka})",
        )
        valittu_tekija = st.selectbox(
            "Valitse työntekijä",
            tyontekijat,
            format_func=lambda t: f"{t.tyo_id} — {t.nimi}",
        )

        if st.button("Määritä vuoro"):
            ok, viesti = maarita_vuoro(valittu_vuoro, valittu_tekija)
            if ok:
                st.success(viesti)
                st.rerun()
            else:
                st.warning(viesti)
    else:
        st.info("Ei vapaita työtehtäviä tällä hetkellä.")

    st.subheader("Poissaolojen kirjaus")
    col1, col2, col3 = st.columns(3)
    with col1:
        poissa_tekija = st.selectbox(
            "Työntekijä poissaoloon",
            tyontekijat,
            key="poissa_tekija",
            format_func=lambda t: t.nimi,
        )
    with col2:
        alku = st.date_input("Alkupäivä", value=date(2026, 12, 1))
    with col3:
        loppu = st.date_input("Loppupäivä", value=date(2026, 12, 1))

    if st.button("Merkitse poissaolo"):
        try:
            viesti = lisaa_poissaolovali(poissa_tekija, alku, loppu)
            st.session_state["poissaolo_vahvistus"] = viesti
            st.rerun()
        except ValueError as e:
            st.error(str(e))

    st.subheader("Työntekijöiden hallinta")
    col_lisaa, col_poista = st.columns(2)

    with col_lisaa:
        st.write("**Lisää uusi työntekijä**")
        uusi_id = st.text_input("Työntekijä-ID", placeholder="esim. S04")
        uusi_nimi = st.text_input("Nimi", placeholder="esim. Leo Lahtinen")

        if st.button("Lisää työntekijä"):
            id_siisti = uusi_id.strip()
            nimi_siisti = uusi_nimi.strip()
            if not id_siisti or not nimi_siisti:
                st.warning("Anna sekä työntekijä-ID että nimi.")
            elif any(t.tyo_id == id_siisti for t in tyontekijat):
                st.warning(f"Työntekijä-ID '{id_siisti}' on jo käytössä.")
            else:
                uusi = tyontekija(tyo_id=id_siisti, nimi=nimi_siisti)
                tyontekijat.append(uusi)
                st.success(
                    f"Lisättiin työntekijä {uusi.nimi} ({uusi.tyo_id}).")
                st.rerun()

    with col_poista:
        st.write("**Poista työntekijä**")
        if tyontekijat:
            poistettava = st.selectbox(
                "Valitse poistettava työntekijä",
                tyontekijat,
                key="poistettava_tyontekija",
                format_func=lambda t: f"{t.tyo_id} — {t.nimi}",
            )
            if st.button("Poista työntekijä"):
                ok, viesti = poista_tyontekija(tyontekijat, tehtavat,
                                               poistettava)
                if ok:
                    st.success(viesti)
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
        uusi_paikka = st.text_input("paikka", placeholder="esim. Hämeenkatu 36")
        uusi_pvm = st.date_input("Päivämäärä", value=date.today(), key="uusi_vuoro_pvm")

        if st.button("Lisää työvuoro"):
            tehtava_siisti = uusi_tehtava.strip()
            paikka_siisti = uusi_paikka.strip()
            if not tehtava_siisti or not paikka_siisti:
                st.warning("Anna sekä tehtävä että paikka.")
            else:
                uusi = tyotehtava(
                    tehtava=tehtava_siisti,
                    paikka=paikka_siisti,
                    pvm=uusi_pvm,
                    vapaa=True,
                )
                tehtavat.append(uusi)
                st.success(
                    f"Lisättiin työvuoro '{uusi.tehtava}' ({uusi.paikka}, {uusi.pvm}).")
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
                ok, viesti = poista_tyotehtava(tyontekijat, tehtavat,
                                               poistettava_vuoro)
                if ok:
                    st.success(viesti)
                    st.rerun()
                else:
                    st.warning(viesti)
        else:
            st.info("Ei työvuoroja poistettavaksi.")

    st.subheader("Nykytila")
    if "poissaolo_vahvistus" in st.session_state:
        st.success(st.session_state.pop("poissaolo_vahvistus"))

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
        tila = "Vapaa" if v.vapaa else f"Varattu ({v.tyontekija.nimi if v.tyontekija else '-'})"
        st.write(f"- {v.pvm} | {v.tehtava} | {v.paikka} | {tila}")


if __name__ == '__main__':
    main()


