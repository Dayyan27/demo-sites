const defaults = {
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

export const img = (name) => `${import.meta.env.BASE_URL}images/${name}.jpg`;

export default site;
