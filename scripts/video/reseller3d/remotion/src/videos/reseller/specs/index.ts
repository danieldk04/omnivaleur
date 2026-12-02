import double from "./double.json";
import price from "./price.json";
import time from "./time.json";
import shelf from "./shelf.json";
const mk = (j: any) => ({ spec: j.spec, words: j.words });
export default { double: mk(double), price: mk(price), time: mk(time), shelf: mk(shelf) } as Record<string, { spec: any; words: any }>;
