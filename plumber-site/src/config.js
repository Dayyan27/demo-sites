import { niches } from "./niches.js";

const defaults = {
  niche: "plumber",
  name: "AquaFlow",
  tagline: "Plumbing & Drain",
  phone: "(555) 014-2290",
  email: "hello@aquaflowplumbing.com",
  city: "Springfield",
  region: "IL",
  country: "US",
  address: "",
  serviceAreas: ["Springfield"],
  hours: [["Mon - Fri", "7:00 AM - 7:00 PM"]],
  emergencyLine: "24/7 Emergency Service",
  stats: [],
  facebook: "",
  instagram: "",
  google: "",
  credit: "",
};

const site = { ...defaults, ...(typeof window !== "undefined" ? window.SITE_CONFIG : {}) };

site.fullName = `${site.name} ${site.tagline}`.trim();
site.phoneHref = `tel:+${(site.country === "US" || site.country === "CA" ? "1" : "") + site.phone.replace(/\D/g, "").replace(/^1(?=\d{10}$)/, "")}`;
site.location = [site.city, site.region].filter(Boolean).join(", ");

export const niche = niches[site.niche] || niches.plumber;
const fill = (t) => t.replaceAll("{name}", site.fullName).replaceAll("{city}", site.city);
niche.heroText = fill(niche.heroText);
niche.finalText = fill(niche.finalText);

export const img = (name) => `${import.meta.env.BASE_URL}images/${niche.dir}${niche.imgMap[name] || name}.jpg`;

export default site;
