// Feature modules in load order. Each may export startup(ev), start() and init().
import * as sites from "./world/sites.js"; import * as people from "./world/people.js"; import * as travel from "./world/travel.js"; import * as origin from "./origin/origin.js";
export const MODULES = [sites, people, travel, origin];
