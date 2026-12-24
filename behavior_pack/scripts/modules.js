// Feature modules in load order. Each may export startup(ev), start() and init().
import * as sites from "./world/sites.js"; import * as people from "./world/people.js"; import * as travel from "./world/travel.js"; import * as origin from "./origin/origin.js";
import * as quests from "./quests/quests.js"; import * as talk from "./quests/talk.js"; import * as guild from "./guilds/guild.js"; import * as party from "./guilds/party.js"; import * as menus from "./ui/menus.js"; import * as events from "./world/events.js"; import * as ambience from "./world/ambience.js"; import * as commands from "./debug/commands.js";
export const MODULES = [sites, people, travel, origin, quests, talk, guild, party, menus, events, ambience, commands];
