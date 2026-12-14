import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./index.css";
import App from "./App.jsx";
import site from "./config.js";

document.title = `${site.fullName} | Trusted Plumbers in ${site.location}`;
document
  .querySelector('meta[name="description"]')
  ?.setAttribute(
    "content",
    `${site.fullName} provides emergency plumbing, drain cleaning, water heater repair, leak detection and pipe replacement in ${site.location} and nearby areas. Call ${site.phone}.`,
  );

const schema = {
  "@context": "https://schema.org",
  "@type": "Plumber",
  name: site.fullName,
  telephone: site.phoneHref.replace("tel:", ""),
  areaServed: site.serviceAreas,
  address: {
    "@type": "PostalAddress",
    ...(site.address ? { streetAddress: site.address } : {}),
    addressLocality: site.city,
    addressRegion: site.region,
    addressCountry: site.country,
  },
  ...(site.email ? { email: site.email } : {}),
  sameAs: [site.facebook, site.instagram, site.google].filter(Boolean),
};
const ld = document.createElement("script");
ld.type = "application/ld+json";
ld.textContent = JSON.stringify(schema);
document.head.appendChild(ld);

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
