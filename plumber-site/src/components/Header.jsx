import { AnimatePresence, motion } from "framer-motion";
import { Clock, Menu, Phone, ShieldCheck, X } from "lucide-react";
import { useEffect, useState } from "react";
import site, { niche } from "../config.js";
import { Logo } from "./ui.jsx";

const links = [
  ["Home", "top"],
  ["Services", "services"],
  ["About Us", "about"],
  ["Reviews", "reviews"],
  ["Contact", "contact"],
];

export function AnnouncementBar() {
  return (
    <div className="bg-ink text-white/80">
      <div className="container-x flex h-11 items-center justify-center gap-6 text-xs font-semibold sm:justify-between">
        <p className="flex items-center gap-2">
          <span className="relative flex h-2 w-2">
            <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-aqua opacity-75 motion-reduce:hidden" />
            <span className="relative inline-flex h-2 w-2 rounded-full bg-aqua" />
          </span>
          <span>
            {site.emergencyLine} <span className="hidden sm:inline">&middot; Call</span>{" "}
            <a href={site.phoneHref} className="font-bold text-white underline-offset-4 hover:text-aqua hover:underline">
              {site.phone}
            </a>
          </span>
        </p>
        <div className="hidden items-center gap-6 md:flex">
          <span className="flex items-center gap-2">
            <ShieldCheck className="h-4 w-4 text-aqua" aria-hidden="true" /> Licensed &amp; insured {niche.pros}
          </span>
          <span className="flex items-center gap-2">
            <Clock className="h-4 w-4 text-aqua" aria-hidden="true" /> Same-day appointments
          </span>
        </div>
      </div>
    </div>
  );
}

export function Navbar() {
  const [scrolled, setScrolled] = useState(false);
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState("top");

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 40);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  useEffect(() => {
    const ids = links.map(([, id]) => id);
    const io = new IntersectionObserver(
      (entries) => {
        entries.forEach((e) => e.isIntersecting && setActive(e.target.id));
      },
      { rootMargin: "-45% 0px -50% 0px" },
    );
    ids.forEach((id) => {
      const el = document.getElementById(id);
      if (el) io.observe(el);
    });
    return () => io.disconnect();
  }, []);

  useEffect(() => {
    document.body.style.overflow = open ? "hidden" : "";
    const onKey = (e) => e.key === "Escape" && setOpen(false);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);

  return (
    <header
      className={`fixed inset-x-0 z-50 px-3 transition-[top] duration-500 ease-out sm:px-6 ${scrolled ? "top-3" : "top-[3.75rem]"}`}
    >
      <motion.nav
        initial={{ y: -30, opacity: 0 }}
        animate={{ y: 0, opacity: 1 }}
        transition={{ duration: 0.8, ease: [0.22, 1, 0.36, 1], delay: 0.1 }}
        aria-label="Main"
        className={`mx-auto flex max-w-6xl items-center justify-between rounded-full py-2 pr-2 pl-4 transition-all duration-500 sm:pl-5 ${
          scrolled ? "bg-white/90 shadow-[0_20px_50px_-20px_rgba(8,21,43,0.45)] backdrop-blur-xl" : "bg-white shadow-lg shadow-ink/10"
        }`}
      >
        <Logo />
        <ul className="hidden items-center gap-1 lg:flex">
          {links.map(([label, id]) => (
            <li key={id}>
              <a
                href={`#${id}`}
                className={`relative rounded-full px-4 py-2 text-sm font-semibold transition-colors ${
                  active === id ? "text-ink" : "text-navy-900/60 hover:text-ink"
                }`}
              >
                {active === id && (
                  <motion.span layoutId="nav-pill" className="absolute inset-0 -z-10 rounded-full bg-mist" transition={{ type: "spring", stiffness: 380, damping: 32 }} />
                )}
                {label}
              </a>
            </li>
          ))}
        </ul>
        <div className="flex items-center gap-2">
          <a href={site.phoneHref} className="btn btn-dark hidden py-3 sm:inline-flex">
            <Phone className="h-4 w-4 text-aqua" aria-hidden="true" /> Call Now
          </a>
          <a href={site.phoneHref} aria-label={`Call ${site.phone}`} className="grid h-11 w-11 place-items-center rounded-full bg-ink text-aqua sm:hidden">
            <Phone className="h-4 w-4" aria-hidden="true" />
          </a>
          <button
            type="button"
            onClick={() => setOpen((o) => !o)}
            aria-expanded={open}
            aria-controls="mobile-menu"
            aria-label={open ? "Close menu" : "Open menu"}
            className="grid h-11 w-11 place-items-center rounded-full bg-mist text-ink transition-colors hover:bg-line lg:hidden"
          >
            <AnimatePresence mode="wait" initial={false}>
              <motion.span key={open ? "x" : "m"} initial={{ rotate: -90, opacity: 0 }} animate={{ rotate: 0, opacity: 1 }} exit={{ rotate: 90, opacity: 0 }} transition={{ duration: 0.2 }}>
                {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
              </motion.span>
            </AnimatePresence>
          </button>
        </div>
      </motion.nav>

      <AnimatePresence>
        {open && (
          <>
            <motion.div
              className="fixed inset-0 -z-10 bg-ink/50 backdrop-blur-sm lg:hidden"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setOpen(false)}
            />
            <motion.div
              id="mobile-menu"
              initial={{ opacity: 0, y: -16, scale: 0.97 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: -12, scale: 0.98 }}
              transition={{ duration: 0.35, ease: [0.22, 1, 0.36, 1] }}
              className="mx-auto mt-3 max-w-6xl origin-top overflow-hidden rounded-3xl bg-white p-3 shadow-2xl lg:hidden"
            >
              <motion.ul initial="hidden" animate="show" variants={{ show: { transition: { staggerChildren: 0.05, delayChildren: 0.05 } } }}>
                {links.map(([label, id]) => (
                  <motion.li key={id} variants={{ hidden: { opacity: 0, x: -16 }, show: { opacity: 1, x: 0 } }}>
                    <a
                      href={`#${id}`}
                      onClick={() => setOpen(false)}
                      className="flex items-center justify-between rounded-2xl px-4 py-3.5 font-display text-2xl font-semibold text-ink hover:bg-mist"
                    >
                      {label}
                      <span className={`h-2 w-2 rounded-full ${active === id ? "bg-aqua" : "bg-transparent"}`} />
                    </a>
                  </motion.li>
                ))}
              </motion.ul>
              <a href={site.phoneHref} className="btn btn-aqua mt-2 w-full py-4 text-base">
                <Phone className="h-4 w-4" aria-hidden="true" /> Call {site.phone}
              </a>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </header>
  );
}
