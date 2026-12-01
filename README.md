# siivous-minidemo
Nopea demo joka helpottaa siivousyrityksen vuorosuunnittelua tai päivittäistä työnjohtoa.

Sovellus käyttää esimerkkidataa ja säilyttää muutokset vain aktiivisessa istunnossa (st.session_state).
Tiedot eivät tallennu pysyvästi tietokantaan tai levylle.

## Ominaisuudet
- **Vapaiden vuorojen määrittäminen:** Kohdista vapaana olevia työvuoroja työntekijöille.
- **Poissaolojen kirjaaminen:** Tallenna työntekijöiden poissaolopäiviä tai -jaksoja.
- **Henkilöstön ja vuorojen hallinta:** Lisää ja poista työntekijöitä sekä työtehtäviä.
- **Nykytilan seuranta:** Näytä työntekijöiden varatut vuorot, poissaolot ja tehtävien tila.

## Käyttöönotto ja käynnistys

```bash
pip install -r requirements.txt
streamlit run main.py
