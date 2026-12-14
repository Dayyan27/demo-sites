import site, { niche } from "./config.js";

export const services = niche.services;
export const reasons = niche.reasons;
export const testimonials = niche.testimonials;
export const faqs = niche.faqs(site);
export const steps = niche.steps;
