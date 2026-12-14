import { motion, useReducedMotion, useScroll, useTransform } from "framer-motion";
import { ArrowRight, CalendarCheck, CircleCheck, PhoneCall, Siren, Wrench } from "lucide-react";
import { useRef } from "react";
import site, { img } from "../config.js";
import { reasons, steps } from "../content.js";
import { Counter, Reveal, SectionHeading } from "./ui.jsx";
import { rise, stagger } from "../motion.js";

function useParallax(distance = 60) {
  const ref = useRef(null);
  const reduce = useReducedMotion();
  const { scrollYProgress } = useScroll({ target: ref, offset: ["start end", "end start"] });
  const y = useTransform(scrollYProgress, [0, 1], reduce ? [0, 0] : [distance, -distance]);
  return [ref, y];
}

export function WhyUs() {
  const [ref, y] = useParallax(50);
  const [ref2, y2] = useParallax(90);
  return (
    <section className="bg-white py-24 sm:py-32">
      <div className="container-x grid items-center gap-16 lg:grid-cols-[1fr_1.1fr]">
        <div ref={ref} className="relative mx-auto w-full max-w-lg lg:max-w-none">
          <Reveal className="relative overflow-hidden rounded-[2rem]">
            <motion.img style={{ y, scale: 1.15 }} src={img("wrench")} alt="Plumber holding a pipe wrench in front of a wall of professional tools" loading="lazy" className="aspect-[4/5] w-full object-cover" />
          </Reveal>
          <motion.div ref={ref2} style={{ y: y2 }} className="absolute -right-4 -bottom-10 w-1/2 sm:-right-10">
            <Reveal delay={0.2} className="overflow-hidden rounded-[1.5rem] border-8 border-white shadow-2xl">
              <img src={img("pipes")} alt="New plumbing pipes installed inside a wall" loading="lazy" className="aspect-square w-full object-cover" />
            </Reveal>
          </motion.div>
          <Reveal delay={0.3} className="absolute top-8 -left-3 sm:-left-8">
            <div className="rounded-2xl bg-ink p-5 text-white shadow-2xl">
              <p className="font-display text-4xl font-semibold text-aqua">
                <Counter value={100} suffix="%" />
              </p>
              <p className="mt-1 max-w-[9rem] text-xs font-semibold text-white/70">Upfront pricing on every job we quote</p>
            </div>
          </Reveal>
        </div>

        <div>
          <SectionHeading
            eyebrow="Why choose us"
            title={
              <>
                Plumbing done properly, <span className="text-aqua-600 italic">the first time.</span>
              </>
            }
            text="We built our reputation one service call at a time by showing up when we say we will, explaining the problem honestly and leaving every home cleaner than we found it."
          />
          <motion.ul initial="hidden" whileInView="show" viewport={{ once: true, amount: 0.2 }} variants={stagger} className="mt-10 grid gap-x-8 gap-y-7 sm:grid-cols-2">
            {reasons.map((r) => (
              <motion.li key={r.title} variants={rise} className="group flex gap-4">
                <span className="grid h-12 w-12 shrink-0 place-items-center rounded-2xl bg-mist text-aqua-600 transition-all duration-500 group-hover:-translate-y-1 group-hover:bg-ink group-hover:text-aqua">
                  <r.icon className="h-6 w-6" aria-hidden="true" />
                </span>
                <div>
                  <h3 className="font-bold text-ink">{r.title}</h3>
                  <p className="mt-1 text-sm leading-relaxed text-navy-900/60">{r.text}</p>
                </div>
              </motion.li>
            ))}
          </motion.ul>
        </div>
      </div>

      {site.stats.length > 0 && (
        <div className="container-x mt-28">
          <motion.dl
            initial="hidden"
            whileInView="show"
            viewport={{ once: true, amount: 0.4 }}
            variants={stagger}
            className="grid grid-cols-2 gap-px overflow-hidden rounded-[2rem] bg-line lg:grid-cols-4"
          >
            {site.stats.map((s) => (
              <motion.div key={s.label} variants={rise} className="bg-mist px-6 py-9 text-center sm:py-11">
                <dt className="sr-only">{s.label}</dt>
                <dd className="font-display text-4xl font-semibold text-ink sm:text-5xl">
                  <Counter value={s.value} suffix={s.suffix} />
                </dd>
                <dd className="mt-2 text-sm font-semibold text-navy-900/60">{s.label}</dd>
              </motion.div>
            ))}
          </motion.dl>
        </div>
      )}
    </section>
  );
}

export function EmergencyCTA() {
  const reduce = useReducedMotion();
  return (
    <section aria-labelledby="emergency-title" className="bg-white px-3 sm:px-6">
      <div className="relative isolate overflow-hidden rounded-[2rem] bg-aqua px-6 py-20 text-ink sm:rounded-[2.5rem] sm:py-24">
        <div aria-hidden="true" className="absolute inset-0 -z-10">
          {[0, 1, 2, 3].map((i) => (
            <motion.span
              key={i}
              className="absolute top-1/2 left-1/2 h-[28rem] w-[28rem] -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-ink/10"
              animate={reduce ? {} : { scale: [0.4, 2.4], opacity: [0.8, 0] }}
              transition={{ duration: 8, repeat: Infinity, delay: i * 2, ease: "easeOut" }}
            />
          ))}
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_20%_20%,rgba(255,255,255,0.45),transparent_45%)]" />
        </div>
        <div className="container-x flex flex-col items-center text-center">
          <Reveal>
            <span className="inline-flex items-center gap-2 rounded-full bg-ink px-4 py-2 text-xs font-bold tracking-[0.2em] text-aqua uppercase">
              <Siren className="h-4 w-4" aria-hidden="true" /> Plumbing emergency?
            </span>
          </Reveal>
          <Reveal delay={0.1}>
            <h2 id="emergency-title" className="heading mt-6 max-w-3xl text-4xl leading-[1.02] sm:text-6xl">
              Burst pipe or flooding? Don&apos;t wait. Call us right now.
            </h2>
          </Reveal>
          <Reveal delay={0.2}>
            <p className="mt-5 max-w-xl text-base font-medium text-ink/70 sm:text-lg">
              Every minute counts when water is where it shouldn&apos;t be. Shut off your main valve if you can, then call. We&apos;ll guide you through it.
            </p>
          </Reveal>
          <Reveal delay={0.3}>
            <a href={site.phoneHref} className="group mt-10 flex flex-col items-center gap-6 sm:flex-row" aria-label={`Call ${site.phone} now`}>
              <span className="ring-ping relative grid h-20 w-20 place-items-center rounded-full bg-ink text-aqua transition-transform duration-300 group-hover:scale-110">
                <PhoneCall className="h-8 w-8" aria-hidden="true" />
              </span>
              <span className="font-display text-5xl font-semibold tracking-tight underline-offset-8 group-hover:underline sm:text-7xl">{site.phone}</span>
            </a>
          </Reveal>
          <p className="mt-8 text-sm font-bold tracking-wide text-ink/70 uppercase">{site.emergencyLine}</p>
        </div>
      </div>
    </section>
  );
}

export function About() {
  const [ref, y] = useParallax(60);
  const values = ["Honest advice, even when the fix is simple", "Respect for your home and your time", "Work that meets or exceeds local code", "Clear communication from call to clean-up"];
  return (
    <section id="about" className="bg-white py-24 sm:py-32">
      <div className="container-x grid items-center gap-14 lg:grid-cols-2 lg:gap-20">
        <div className="order-2 lg:order-1">
          <SectionHeading
            eyebrow="About us"
            title={
              <>
                Your neighborhood plumbers, <span className="text-aqua-600 italic">built on trust.</span>
              </>
            }
            text={`${site.fullName} is a local, family-minded plumbing company serving ${site.location} and the surrounding communities. We started with a simple idea: treat every customer's home like our own and never leave a job until it's done right.`}
          />
          <Reveal delay={0.2}>
            <p className="mt-5 leading-relaxed text-navy-900/65">
              Today our licensed team handles everything from small repairs to complete commercial installations, with the same care, punctuality and pride on every visit.
            </p>
          </Reveal>
          <motion.ul initial="hidden" whileInView="show" viewport={{ once: true }} variants={stagger} className="mt-8 grid gap-3 sm:grid-cols-2">
            {values.map((v) => (
              <motion.li key={v} variants={rise} className="flex items-start gap-3 rounded-2xl bg-mist p-4 text-sm font-semibold text-ink">
                <CircleCheck className="mt-0.5 h-5 w-5 shrink-0 text-aqua-600" aria-hidden="true" /> {v}
              </motion.li>
            ))}
          </motion.ul>
          <Reveal delay={0.2} className="mt-10 flex flex-wrap items-center gap-6">
            <a href="#contact" className="btn btn-dark group px-7 py-4">
              Book a visit <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1" aria-hidden="true" />
            </a>
            <a href={site.phoneHref} className="font-bold text-ink underline decoration-aqua decoration-2 underline-offset-8 hover:text-aqua-600">
              or call {site.phone}
            </a>
          </Reveal>
        </div>

        <div ref={ref} className="relative order-1 lg:order-2">
          <Reveal className="overflow-hidden rounded-[2rem]">
            <motion.img style={{ y, scale: 1.15 }} src={img("about")} alt="Plumber in work overalls repairing pipes in a modern bathroom" loading="lazy" className="aspect-[4/5] w-full object-cover sm:aspect-[5/5]" />
          </Reveal>
          <Reveal delay={0.25} className="absolute right-4 -bottom-8 left-4 sm:right-auto sm:-left-8 sm:w-72">
            <div className="flex items-center gap-4 rounded-2xl bg-ink p-5 text-white shadow-2xl">
              <span className="grid h-12 w-12 shrink-0 place-items-center rounded-xl bg-aqua text-ink">
                <Wrench className="h-6 w-6" aria-hidden="true" />
              </span>
              <p className="text-sm font-semibold leading-snug">Locally owned &amp; operated in {site.city}</p>
            </div>
          </Reveal>
        </div>
      </div>
    </section>
  );
}

export function Process() {
  const icons = [PhoneCall, CalendarCheck, Wrench];
  return (
    <section className="relative overflow-hidden bg-ink py-24 text-white sm:py-32">
      <div aria-hidden="true" className="absolute -top-40 right-0 h-96 w-96 rounded-full bg-aqua/10 blur-3xl" />
      <div className="container-x relative">
        <SectionHeading light center eyebrow="How it works" title={<>Fixed in three <span className="text-aqua italic">simple steps.</span></>} text="No runaround and no guesswork. Here is exactly what happens when you call." />

        <div className="relative mt-16">
          <svg aria-hidden="true" className="absolute top-10 left-[16%] hidden h-4 w-[68%] lg:block" preserveAspectRatio="none" viewBox="0 0 100 4">
            <motion.path
              d="M0 2 H100"
              stroke="var(--color-aqua)"
              strokeWidth="0.6"
              strokeDasharray="1.5 1.5"
              fill="none"
              initial={{ pathLength: 0 }}
              whileInView={{ pathLength: 1 }}
              viewport={{ once: true, amount: 0.6 }}
              transition={{ duration: 1.6, ease: "easeInOut", delay: 0.3 }}
            />
          </svg>
          <motion.ol initial="hidden" whileInView="show" viewport={{ once: true, amount: 0.3 }} variants={{ show: { transition: { staggerChildren: 0.3 } } }} className="grid gap-12 lg:grid-cols-3 lg:gap-8">
            {steps.map((s, i) => {
              const Icon = icons[i];
              return (
                <motion.li key={s.title} variants={rise} className="group relative flex flex-col items-center text-center">
                  <span className="relative grid h-20 w-20 place-items-center rounded-full bg-navy-800 ring-8 ring-ink transition-all duration-500 group-hover:bg-aqua">
                    <Icon className="h-8 w-8 text-aqua transition-colors duration-500 group-hover:text-ink" aria-hidden="true" />
                    <span className="absolute -top-1 -right-1 grid h-8 w-8 place-items-center rounded-full bg-aqua font-display text-sm font-bold text-ink ring-4 ring-ink">{i + 1}</span>
                  </span>
                  <h3 className="mt-7 font-display text-2xl font-semibold">{s.title}</h3>
                  <p className="mt-3 max-w-xs text-sm leading-relaxed text-white/60">{s.text}</p>
                </motion.li>
              );
            })}
          </motion.ol>
        </div>

        <Reveal className="mt-16 flex justify-center">
          <a href="#contact" className="btn btn-aqua group px-7 py-4 text-base">
            Start with step one <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1" aria-hidden="true" />
          </a>
        </Reveal>
      </div>
    </section>
  );
}
