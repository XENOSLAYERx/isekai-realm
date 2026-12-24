// Feature modules in load order. Each may export startup(ev), start() and init().
import * as sites from "./world/sites.js";
export const MODULES = [sites];
