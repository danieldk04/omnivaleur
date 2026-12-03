import double from "./double.json";
import price from "./price.json";
import time from "./time.json";
import shelf from "./shelf.json";
import nlAvond from "./nl-avond.json";
import nlLaatsteprijs from "./nl-laatsteprijs.json";
import nlFoto from "./nl-foto.json";
import nlDubbel from "./nl-dubbel.json";
import nlPrijs from "./nl-prijs.json";
import nlOverzicht from "./nl-overzicht.json";
import nlUren from "./nl-uren.json";
const mk = (j: any) => ({ spec: j.spec, words: j.words });
export default {
  double: mk(double), price: mk(price), time: mk(time), shelf: mk(shelf),
  "nl-avond": mk(nlAvond), "nl-laatsteprijs": mk(nlLaatsteprijs), "nl-foto": mk(nlFoto), "nl-dubbel": mk(nlDubbel),
  "nl-prijs": mk(nlPrijs), "nl-overzicht": mk(nlOverzicht), "nl-uren": mk(nlUren),
} as Record<string, { spec: any; words: any }>;
