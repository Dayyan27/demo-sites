import {
  Siren,
  Waves,
  Flame,
  ScanSearch,
  Wrench,
  ShowerHead,
  CookingPot,
  Building2,
  Users,
  BadgeDollarSign,
  Timer,
  Gauge,
  Award,
  HeartHandshake,
} from "lucide-react";
import site from "./config.js";

export const services = [
  {
    title: "Emergency Plumbing",
    icon: Siren,
    image: "emergency",
    text: "Burst pipe, overflowing toilet or no water at all? Call and a plumber is dispatched fast to stop the damage and fix the cause.",
  },
  {
    title: "Drain Cleaning",
    icon: Waves,
    image: "drain",
    text: "Slow sinks, backed-up showers and main line clogs cleared with professional augers and hydro-jetting that leaves pipes like new.",
  },
  {
    title: "Water Heater Installation & Repair",
    icon: Flame,
    image: "water-heater",
    text: "Tank and tankless water heaters repaired, flushed or replaced, sized properly for your household so hot water never runs out.",
  },
  {
    title: "Leak Detection",
    icon: ScanSearch,
    image: "leak",
    text: "Pressure testing and pinpoint detection that finds hidden leaks behind walls and under slabs with minimal disruption to your home.",
  },
  {
    title: "Pipe Repair & Replacement",
    icon: Wrench,
    image: "pipes",
    text: "From a single cracked fitting to whole-home repiping in PEX or copper, done cleanly, to code, and built to last for decades.",
  },
  {
    title: "Bathroom Plumbing",
    icon: ShowerHead,
    image: "bathroom",
    text: "Toilets, showers, tubs, faucets and vanities installed or repaired, including full rough-in for bathroom renovations.",
  },
  {
    title: "Kitchen Plumbing",
    icon: CookingPot,
    image: "kitchen",
    text: "Sinks, faucets, garbage disposals, dishwashers and ice-maker lines connected correctly the first time, without the mess.",
  },
  {
    title: "Commercial Plumbing",
    icon: Building2,
    image: "commercial",
    text: "Reliable service for offices, restaurants, retail and rental properties, scheduled around your hours to keep you open.",
  },
];

export const reasons = [
  { icon: Users, title: "Experienced Technicians", text: "Trained, background-checked plumbers who have seen it all and fix it right." },
  { icon: BadgeDollarSign, title: "Transparent Pricing", text: "A clear written quote before work begins. No surprises on the final bill." },
  { icon: Timer, title: "Fast Response", text: "Same-day appointments and a priority line for real plumbing emergencies." },
  { icon: Gauge, title: "Professional Equipment", text: "Camera inspection, leak detection and hydro-jetting tools on every truck." },
  { icon: Award, title: "Quality Workmanship", text: "Code-compliant work with quality parts, backed by our workmanship guarantee." },
  { icon: HeartHandshake, title: "Customer-First Approach", text: "Shoe covers on, drop cloths down, and every question answered in plain English." },
];

export const testimonials = [
  {
    name: "Sarah M.",
    place: "Homeowner",
    text: "Our water heater quit on a Sunday morning. They picked up on the first ring, explained the options clearly, and had hot water running again before lunch. Professional from start to finish.",
  },
  {
    name: "David R.",
    place: "Property manager",
    text: "I manage several rental units and these are the only plumbers I call now. Upfront quotes, tidy work, and they always send a photo of the finished job.",
  },
  {
    name: "Jennifer L.",
    place: "Homeowner",
    text: "They found a hidden leak under our slab that two other companies missed. Minimal digging, fair price, and the crew treated our home with real respect.",
  },
  {
    name: "Mark T.",
    place: "Restaurant owner",
    text: "A grease clog backed up our kitchen during the dinner rush. They arrived quickly, cleared the line, and set us up on a maintenance plan so it never happens again.",
  },
];

export const faqs = [
  {
    q: "Do you offer emergency plumbing?",
    a: `Yes. Our ${site.emergencyLine.toLowerCase()} line connects you with an on-call plumber for burst pipes, major leaks, sewer backups and no-water situations. Call ${site.phone} any time.`,
  },
  {
    q: "Are your plumbers licensed and insured?",
    a: "Yes. Every job is handled by licensed plumbers and we carry full liability insurance, so your home and property are protected while we work.",
  },
  {
    q: "Do you provide free estimates?",
    a: "Estimates for planned work such as replacements, remodels and repiping are free. You receive a clear written quote before any work begins.",
  },
  {
    q: "What areas do you serve?",
    a: `We serve ${site.location} and nearby communities including ${site.serviceAreas.slice(0, 5).join(", ")}. Not sure if you're in range? Give us a call.`,
  },
  {
    q: "Do you offer commercial plumbing?",
    a: "Yes. We support offices, restaurants, retail spaces and multi-unit rental properties, with scheduling built around your business hours.",
  },
  {
    q: "How quickly can you respond?",
    a: "Emergency calls are prioritized and we aim to have a plumber on the way right away. Standard repairs are usually booked same-day or next-day.",
  },
];

export const steps = [
  { title: "Contact Our Team", text: "Call or send a request online. A real person listens to the problem and gives you honest advice." },
  { title: "Schedule Your Service", text: "Pick a time that suits you. Your plumber arrives on time with a fully stocked truck." },
  { title: "Get Your Plumbing Fixed", text: "Approve a clear quote, we fix it right, clean up, and make sure you're completely satisfied." },
];
