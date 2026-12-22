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
import jacket from "./jacket.json";
import lowball from "./lowball.json";
import photo from "./photo.json";
import typing from "./typing.json";
import parcels from "./parcels.json";
import ninety from "./ninety.json";
import profit from "./profit.json";
import nlNogerbij from "./nl-nogerbij.json";
import nlMaat from "./nl-maat.json";
import nlTape from "./nl-tape.json";
import nlKringloop from "./nl-kringloop.json";
import nlOphalen from "./nl-ophalen.json";
import nlHonderddagen from "./nl-honderddagen.json";
import nlLaarzen from "./nl-laarzen.json";
import commentary from "./commentary.json";
import signs from "./signs.json";
import fourminutes from "./fourminutes.json";
const mk = (j: any) => ({ spec: j.spec, words: j.words });
export default {
  double: mk(double), price: mk(price), time: mk(time), shelf: mk(shelf),
  "nl-avond": mk(nlAvond), "nl-laatsteprijs": mk(nlLaatsteprijs), "nl-foto": mk(nlFoto), "nl-dubbel": mk(nlDubbel),
  "nl-prijs": mk(nlPrijs), "nl-overzicht": mk(nlOverzicht), "nl-uren": mk(nlUren),
  jacket: mk(jacket), lowball: mk(lowball), photo: mk(photo), typing: mk(typing), parcels: mk(parcels), ninety: mk(ninety), profit: mk(profit),
  "nl-nogerbij": mk(nlNogerbij), "nl-maat": mk(nlMaat), "nl-tape": mk(nlTape), "nl-kringloop": mk(nlKringloop), "nl-ophalen": mk(nlOphalen), "nl-honderddagen": mk(nlHonderddagen), "nl-laarzen": mk(nlLaarzen), commentary: mk(commentary), signs: mk(signs), fourminutes: mk(fourminutes),
} as Record<string, { spec: any; words: any }>;
