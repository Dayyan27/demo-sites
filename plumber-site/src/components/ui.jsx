import { motion, useInView, useReducedMotion, animate } from "framer-motion";
import { useEffect, useRef, useState } from "react";
import { House, Leaf, Snowflake, Zap } from "lucide-react";
import site from "../config.js";

const tradeIcons = { electrician: Zap, hvac: Snowflake, roofer: House, landscaper: Leaf };

export function TradeMark({ className = "h-6 w-6", color = "#22d3c5" }) {
  const Icon = tradeIcons[site.niche];
  if (Icon) return <Icon className={className} color={color} strokeWidth={2.4} aria-hidden="true" />;
  return (
    <svg viewBox="0 0 32 32" className={className} aria-hidden="true">
      <path d="M16 3.5c-4 5.6-8 9.5-8 14a8 8 0 0 0 16 0c0-4.5-4-8.4-8-14Z" fill={color} />
      <path d="M12.5 19a3.5 3.5 0 0 0 3.5 3.5" stroke="#08152b" strokeWidth="2" strokeLinecap="round" fill="none" />
    </svg>
  );
}

const ease = [0.22, 1, 0.36, 1];

export function Reveal({ children, delay = 0, y = 32, x = 0, className = "", as = "div" }) {
  const Comp = motion[as];
  return (
    <Comp
      className={className}
      initial={{ opacity: 0, y, x }}
      whileInView={{ opacity: 1, y: 0, x: 0 }}
      viewport={{ once: true, amount: 0.2 }}
      transition={{ duration: 0.8, delay, ease }}
    >
      {children}
    </Comp>
  );
}

export function Counter({ value, suffix = "" }) {
  const ref = useRef(null);
  const inView = useInView(ref, { once: true, amount: 0.6 });
  const reduce = useReducedMotion();
  const [n, setN] = useState(0);
  const shown = reduce ? value : n;

  useEffect(() => {
    if (!inView || reduce) return;
    const controls = animate(0, value, {
      duration: 2,
      ease: "easeOut",
      onUpdate: (v) => setN(Math.round(v)),
    });
    return () => controls.stop();
  }, [inView, value, reduce]);

  return (
    <span ref={ref} aria-label={`${value.toLocaleString()}${suffix}`}>
      <span aria-hidden="true">
        {shown.toLocaleString()}
        {suffix}
      </span>
    </span>
  );
}

export function Logo({ light = false, className = "" }) {
  return (
    <a href="#top" className={`group flex items-center gap-2.5 ${className}`} aria-label={`${site.fullName} home`}>
      <span className={`relative grid h-10 w-10 shrink-0 place-items-center rounded-xl transition-transform ${light ? "bg-white/10 ring-1 ring-white/15" : "bg-ink"} duration-500 group-hover:rotate-[-8deg]`}>
        <TradeMark />
      </span>
      <span className="leading-none">
        <span className={`block font-display text-xl font-bold tracking-tight ${light ? "text-white" : "text-ink"}`}>
          {site.name}
        </span>
        {site.tagline && (
          <span className={`mt-1 block text-[10px] font-bold tracking-[0.24em] uppercase ${light ? "text-aqua" : "text-aqua-600"}`}>
            {site.tagline}
          </span>
        )}
      </span>
    </a>
  );
}

export function SectionHeading({ eyebrow, title, text, light = false, center = false, className = "" }) {
  return (
    <div className={`${center ? "mx-auto text-center" : ""} max-w-2xl ${className}`}>
      <Reveal>
        <p className={`eyebrow ${light ? "text-aqua" : "text-aqua-600"} ${center ? "justify-center" : ""}`}>{eyebrow}</p>
      </Reveal>
      <Reveal delay={0.08}>
        <h2 className={`heading mt-4 text-4xl leading-[1.05] sm:text-5xl ${light ? "text-white" : "text-ink"}`}>{title}</h2>
      </Reveal>
      {text && (
        <Reveal delay={0.16}>
          <p className={`mt-5 text-base leading-relaxed sm:text-lg ${light ? "text-white/70" : "text-navy-900/65"}`}>{text}</p>
        </Reveal>
      )}
    </div>
  );
}

const socialPaths = {
  facebook:
    "M14 8.5V6.6c0-.8.2-1.3 1.4-1.3H17V2.2C16.7 2.1 15.7 2 14.6 2 12.2 2 10.6 3.4 10.6 6.1v2.4H8v3.4h2.6V22H14V11.9h2.7l.4-3.4H14Z",
  instagram:
    "M12 7.4a4.6 4.6 0 1 0 0 9.2 4.6 4.6 0 0 0 0-9.2Zm0 7.6a3 3 0 1 1 0-6 3 3 0 0 1 0 6Zm5.9-7.8a1.1 1.1 0 1 1-2.2 0 1.1 1.1 0 0 1 2.2 0ZM21 8.1c-.1-1.5-.4-2.8-1.5-3.9S17.1 2.7 15.6 2.6c-1.5-.1-6-.1-7.5 0-1.5.1-2.8.4-3.9 1.5S2.7 6.6 2.6 8.1c-.1 1.5-.1 6 0 7.5.1 1.5.4 2.8 1.5 3.9s2.4 1.4 3.9 1.5c1.5.1 6 .1 7.5 0 1.5-.1 2.8-.4 3.9-1.5s1.4-2.4 1.5-3.9c.1-1.5.1-6 0-7.5Zm-2 9.2a3 3 0 0 1-1.7 1.7c-1.2.5-4 .4-5.3.4s-4.1.1-5.3-.4A3 3 0 0 1 5 17.3c-.5-1.2-.4-4-.4-5.3s-.1-4.1.4-5.3A3 3 0 0 1 6.7 5c1.2-.5 4-.4 5.3-.4s4.1-.1 5.3.4A3 3 0 0 1 19 6.7c.5 1.2.4 4 .4 5.3s.1 4.1-.4 5.3Z",
  google:
    "M21.4 10.2H12v3.9h5.4c-.5 2.5-2.6 3.9-5.4 3.9a6 6 0 0 1 0-12c1.5 0 2.8.5 3.8 1.4l2.9-2.9A10 10 0 1 0 12 22c5 0 9.6-3.6 9.6-10 0-.6-.1-1.2-.2-1.8Z",
};

export function SocialIcons({ className = "" }) {
  const links = [
    ["facebook", site.facebook, "Facebook"],
    ["instagram", site.instagram, "Instagram"],
    ["google", site.google, "Google Business Profile"],
  ].filter(([, url]) => url);
  if (!links.length) return null;
  return (
    <div className={`flex gap-3 ${className}`}>
      {links.map(([key, url, label]) => (
        <a
          key={key}
          href={url}
          target="_blank"
          rel="noopener noreferrer"
          aria-label={`${site.fullName} on ${label}`}
          className="grid h-10 w-10 place-items-center rounded-full border border-white/15 text-white/80 transition-all duration-300 hover:-translate-y-1 hover:border-aqua hover:bg-aqua hover:text-ink"
        >
          <svg viewBox="0 0 24 24" className="h-4 w-4" fill="currentColor" aria-hidden="true">
            <path d={socialPaths[key]} />
          </svg>
        </a>
      ))}
    </div>
  );
}
