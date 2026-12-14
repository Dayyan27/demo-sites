import { motion, useReducedMotion, useScroll, useTransform } from "framer-motion";
import { ArrowRight, BadgeCheck, Phone, ShieldCheck, Star, ThumbsUp, Wrench } from "lucide-react";
import { useRef } from "react";
import site, { img } from "../config.js";

const ease = [0.22, 1, 0.36, 1];
const lines = [["Reliable", "Plumbing."], ["Done", "Right."], ["Every", "Time."]];

export default function Hero() {
  const ref = useRef(null);
  const reduce = useReducedMotion();
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start start", "end start"] });
  const imgY = useTransform(scrollYProgress, [0, 1], ["0%", reduce ? "0%" : "18%"]);
  const imgScale = useTransform(scrollYProgress, [0, 1], [1.08, reduce ? 1.08 : 1.2]);
  const contentY = useTransform(scrollYProgress, [0, 1], [0, reduce ? 0 : -80]);

  return (
    <section id="top" ref={ref} className="relative px-3 pt-3 sm:px-6">
      <div className="relative isolate min-h-[100svh] overflow-hidden rounded-[2rem] bg-navy-900 sm:min-h-[52rem] sm:rounded-[2.5rem] lg:min-h-[100svh] lg:max-h-[60rem]">
        <motion.img
          src={img("hero")}
          alt="Bright modern bathroom with a glass shower and new vanity plumbing"
          style={{ y: imgY, scale: imgScale }}
          className="absolute inset-0 -z-20 h-full w-full object-cover"
          fetchPriority="high"
        />
        <div className="absolute inset-0 -z-10 bg-gradient-to-r from-ink/95 via-ink/70 to-ink/10" />
        <div className="absolute inset-x-0 bottom-0 -z-10 h-1/2 bg-gradient-to-t from-ink/80 to-transparent" />

        <motion.div
          aria-hidden="true"
          className="absolute top-1/4 -left-24 -z-10 h-80 w-80 rounded-full bg-aqua/25 blur-3xl"
          animate={reduce ? {} : { y: [0, 30, 0], x: [0, 20, 0] }}
          transition={{ duration: 12, repeat: Infinity, ease: "easeInOut" }}
        />

        <motion.div style={{ y: contentY }} className="container-x relative flex min-h-[inherit] flex-col justify-center pt-36 pb-40 sm:pt-40 lg:pb-32">
          <motion.p
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.7, delay: 0.3, ease }}
            className="inline-flex w-fit items-center gap-2 rounded-full border border-white/20 bg-white/10 px-4 py-2 text-xs font-bold tracking-wide text-white backdrop-blur-md"
          >
            <BadgeCheck className="h-4 w-4 text-aqua" aria-hidden="true" />
            Trusted local plumbers serving {site.location}
          </motion.p>

          <h1 className="heading mt-7 max-w-4xl text-[2.9rem] leading-[0.98] text-white uppercase sm:text-7xl lg:text-[5.6rem]">
            {lines.map((line, i) => (
              <span key={i} className="block">
                {line.map((w, j) => {
                  const d = 0.45 + (i * 2 + j) * 0.08;
                  return (
                    <span key={w} className="mr-[0.22em] inline-block overflow-hidden pb-[0.08em] align-bottom last:mr-0">
                      <motion.span
                        className={`inline-block ${i === 1 ? "text-aqua italic" : ""}`}
                        initial={{ y: "110%" }}
                        animate={{ y: "0%" }}
                        transition={{ duration: 0.9, delay: d, ease }}
                      >
                        {w}
                      </motion.span>
                    </span>
                  );
                })}
              </span>
            ))}
          </h1>

          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 1.05, ease }}
            className="mt-7 max-w-xl text-base leading-relaxed text-white/75 sm:text-lg"
          >
            From emergency leaks and stubborn clogs to water heaters and full repipes, {site.fullName} delivers honest,
            code-compliant plumbing for homes and businesses, with upfront pricing and a team that respects your space.
          </motion.p>

          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, delay: 1.2, ease }}
            className="mt-9 flex flex-col gap-3 sm:flex-row"
          >
            <a href="#contact" className="btn btn-aqua group px-7 py-4 text-base">
              Get a Free Estimate
              <ArrowRight className="h-4 w-4 transition-transform duration-300 group-hover:translate-x-1" aria-hidden="true" />
            </a>
            <a href={site.phoneHref} className="btn btn-ghost px-7 py-4 text-base">
              <Phone className="h-4 w-4" aria-hidden="true" /> Call Our Team
            </a>
          </motion.div>

          <motion.ul
            initial="hidden"
            animate="show"
            variants={{ show: { transition: { staggerChildren: 0.1, delayChildren: 1.4 } } }}
            className="mt-10 flex flex-wrap gap-x-7 gap-y-3 text-sm font-semibold text-white/85"
          >
            {[
              [ShieldCheck, "Licensed professionals"],
              [Wrench, "Quality workmanship"],
              [ThumbsUp, "Satisfaction guaranteed"],
            ].map(([Icon, label]) => (
              <motion.li key={label} variants={{ hidden: { opacity: 0, y: 10 }, show: { opacity: 1, y: 0 } }} className="flex items-center gap-2">
                <Icon className="h-5 w-5 text-aqua" aria-hidden="true" /> {label}
              </motion.li>
            ))}
          </motion.ul>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 1, delay: 1.5, ease }}
          className="absolute right-6 bottom-6 hidden w-80 lg:block xl:right-10 xl:bottom-10"
        >
          <motion.div
            animate={reduce ? {} : { y: [0, -10, 0] }}
            transition={{ duration: 6, repeat: Infinity, ease: "easeInOut" }}
            className="rounded-3xl border border-white/20 bg-white/10 p-4 text-white shadow-2xl backdrop-blur-xl"
          >
            <div className="flex gap-4">
              <img src={img("tech-sink")} alt="Plumber repairing a sink drain" className="h-20 w-20 rounded-2xl object-cover" loading="lazy" />
              <div>
                <p className="flex items-center gap-1.5 text-xs font-bold text-aqua">
                  <span className="h-1.5 w-1.5 rounded-full bg-aqua" /> Plumbers on call now
                </p>
                <p className="mt-1 font-display text-lg leading-tight font-semibold">Leak? Clog? No hot water?</p>
                <a href={site.phoneHref} className="mt-1 inline-flex items-center gap-1 text-sm font-bold text-white/80 hover:text-aqua">
                  {site.phone} <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                </a>
              </div>
            </div>
          </motion.div>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, scale: 0.6 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 1, delay: 1.3, ease }}
          className="absolute top-40 right-10 hidden xl:block"
          aria-hidden="true"
        >
          <div className="relative grid h-36 w-36 place-items-center">
            <svg viewBox="0 0 100 100" className="animate-spin-slow absolute inset-0 h-full w-full">
              <defs>
                <path id="circle" d="M50 50m-38 0a38 38 0 1 1 76 0a38 38 0 1 1-76 0" />
              </defs>
              <text className="fill-white text-[9.5px] font-bold tracking-[0.3em] uppercase">
                <textPath href="#circle">Licensed &bull; Insured &bull; Trusted &bull; Local &bull;</textPath>
              </text>
            </svg>
            <span className="grid h-16 w-16 place-items-center rounded-full bg-aqua text-ink">
              <Star className="h-7 w-7 fill-ink" />
            </span>
          </div>
        </motion.div>
      </div>
    </section>
  );
}
