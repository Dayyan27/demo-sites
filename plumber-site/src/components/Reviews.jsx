import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import { ChevronLeft, ChevronRight, Info, Plus, Quote, Star } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import site, { img } from "../config.js";
import { faqs, testimonials } from "../content.js";
import { Reveal, SectionHeading } from "./ui.jsx";

export function Testimonials() {
  const [[index, dir], setState] = useState([0, 1]);
  const [paused, setPaused] = useState(false);
  const reduce = useReducedMotion();
  const go = useCallback((d) => setState(([i]) => [(i + d + testimonials.length) % testimonials.length, d]), []);

  useEffect(() => {
    if (paused || reduce) return;
    const t = setInterval(() => go(1), 7000);
    return () => clearInterval(t);
  }, [paused, reduce, go, index]);

  const t = testimonials[index];

  return (
    <section id="reviews" className="relative overflow-hidden bg-mist py-24 sm:py-32">
      <div className="container-x grid gap-14 lg:grid-cols-[0.85fr_1.15fr] lg:items-center">
        <div>
          <SectionHeading
            eyebrow="Customer reviews"
            title={
              <>
                Homeowners sleep better <span className="text-aqua-600 italic">after we leave.</span>
              </>
            }
            text="We measure every job by one thing: would this customer happily call us again? Here's the kind of feedback we work for."
          />
          <Reveal delay={0.2} className="mt-8 flex items-center gap-4">
            <button type="button" onClick={() => go(-1)} aria-label="Previous testimonial" className="grid h-14 w-14 place-items-center rounded-full border border-navy-900/15 text-ink transition-all hover:-translate-x-1 hover:border-ink hover:bg-ink hover:text-white">
              <ChevronLeft className="h-5 w-5" />
            </button>
            <button type="button" onClick={() => go(1)} aria-label="Next testimonial" className="grid h-14 w-14 place-items-center rounded-full bg-ink text-white transition-all hover:translate-x-1 hover:bg-aqua hover:text-ink">
              <ChevronRight className="h-5 w-5" />
            </button>
            <span className="ml-2 font-display text-lg font-semibold text-ink">
              {String(index + 1).padStart(2, "0")} <span className="text-navy-900/30">/ {String(testimonials.length).padStart(2, "0")}</span>
            </span>
          </Reveal>
        </div>

        <Reveal delay={0.1}>
          <div
            className="relative"
            onMouseEnter={() => setPaused(true)}
            onMouseLeave={() => setPaused(false)}
            onFocus={() => setPaused(true)}
            onBlur={() => setPaused(false)}
            role="region"
            aria-roledescription="carousel"
            aria-label="Customer testimonials"
          >
            <div className="absolute -inset-3 -z-0 hidden rotate-2 rounded-[2.25rem] bg-aqua/30 sm:block" aria-hidden="true" />
            <div className="relative min-h-[23rem] overflow-hidden rounded-[2rem] bg-ink p-8 text-white shadow-2xl sm:min-h-[21rem] sm:p-12">
              <img src={img("hero-alt")} alt="" aria-hidden="true" className="absolute inset-0 h-full w-full object-cover opacity-10" loading="lazy" />
              <Quote className="relative h-12 w-12 text-aqua" aria-hidden="true" />
              <AnimatePresence mode="wait" custom={dir} initial={false}>
                <motion.figure
                  key={index}
                  custom={dir}
                  initial={{ opacity: 0, x: dir * 50 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: dir * -50 }}
                  transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
                  className="relative mt-6"
                  aria-live="polite"
                >
                  <div className="flex gap-1" aria-label="5 out of 5 stars">
                    {Array.from({ length: 5 }).map((_, i) => (
                      <Star key={i} className="h-5 w-5 fill-aqua text-aqua" aria-hidden="true" />
                    ))}
                  </div>
                  <blockquote className="mt-5 font-display text-xl leading-relaxed sm:text-2xl">&ldquo;{t.text}&rdquo;</blockquote>
                  <figcaption className="mt-8 flex items-center gap-4">
                    <span className="grid h-12 w-12 place-items-center rounded-full bg-aqua font-display text-lg font-bold text-ink">{t.name[0]}</span>
                    <span>
                      <span className="block font-bold">{t.name}</span>
                      <span className="block text-sm text-white/55">{t.place}</span>
                    </span>
                  </figcaption>
                </motion.figure>
              </AnimatePresence>
            </div>
          </div>
          <div className="mt-6 flex items-center justify-between gap-4">
            <div className="flex gap-2">
              {testimonials.map((_, i) => (
                <button
                  key={i}
                  type="button"
                  onClick={() => setState([i, i > index ? 1 : -1])}
                  aria-label={`Show testimonial ${i + 1}`}
                  aria-current={i === index}
                  className={`h-2.5 rounded-full transition-all duration-500 ${i === index ? "w-10 bg-ink" : "w-2.5 bg-navy-900/20 hover:bg-navy-900/40"}`}
                />
              ))}
            </div>
            <p className="flex items-center gap-1.5 text-xs font-semibold text-navy-900/50">
              <Info className="h-3.5 w-3.5" aria-hidden="true" /> Sample testimonials for demonstration
            </p>
          </div>
        </Reveal>
      </div>
    </section>
  );
}

export function FAQ() {
  const [open, setOpen] = useState(0);
  return (
    <section id="faq" className="bg-white py-24 sm:py-32">
      <div className="container-x grid gap-14 lg:grid-cols-[0.8fr_1.2fr]">
        <div className="lg:sticky lg:top-28 lg:self-start">
          <SectionHeading eyebrow="FAQ" title={<>Questions? <span className="text-aqua-600 italic">We&apos;ve got answers.</span></>} text="The things homeowners ask us most. Can't find yours? Our team is one call away." />
          <Reveal delay={0.2} className="relative mt-10 overflow-hidden rounded-[1.75rem]">
            <img src={img("shower")} alt="Modern shower with matte black fixtures" loading="lazy" className="aspect-[16/10] w-full object-cover" />
            <div className="absolute inset-0 flex flex-col justify-end bg-gradient-to-t from-ink/90 to-transparent p-6 text-white">
              <p className="font-display text-xl font-semibold">Still have a question?</p>
              <a href={site.phoneHref} className="mt-1 font-bold text-aqua hover:underline">
                Call {site.phone}
              </a>
            </div>
          </Reveal>
        </div>

        <ul className="divide-y divide-line border-y border-line">
          {faqs.map((f, i) => {
            const isOpen = open === i;
            return (
              <Reveal as="li" key={f.q} delay={i * 0.05}>
                <h3>
                  <button
                    type="button"
                    id={`faq-btn-${i}`}
                    aria-expanded={isOpen}
                    aria-controls={`faq-panel-${i}`}
                    onClick={() => setOpen(isOpen ? -1 : i)}
                    className="group flex w-full items-center justify-between gap-6 py-6 text-left"
                  >
                    <span className={`font-display text-xl font-semibold transition-colors sm:text-2xl ${isOpen ? "text-aqua-600" : "text-ink group-hover:text-aqua-600"}`}>{f.q}</span>
                    <motion.span
                      animate={{ rotate: isOpen ? 45 : 0 }}
                      transition={{ duration: 0.3 }}
                      className={`grid h-11 w-11 shrink-0 place-items-center rounded-full transition-colors ${isOpen ? "bg-aqua text-ink" : "bg-mist text-ink group-hover:bg-ink group-hover:text-white"}`}
                    >
                      <Plus className="h-5 w-5" aria-hidden="true" />
                    </motion.span>
                  </button>
                </h3>
                <AnimatePresence initial={false}>
                  {isOpen && (
                    <motion.div
                      id={`faq-panel-${i}`}
                      role="region"
                      aria-labelledby={`faq-btn-${i}`}
                      initial={{ height: 0, opacity: 0 }}
                      animate={{ height: "auto", opacity: 1 }}
                      exit={{ height: 0, opacity: 0 }}
                      transition={{ duration: 0.4, ease: [0.22, 1, 0.36, 1] }}
                      className="overflow-hidden"
                    >
                      <p className="max-w-2xl pr-14 pb-7 leading-relaxed text-navy-900/65">{f.a}</p>
                    </motion.div>
                  )}
                </AnimatePresence>
              </Reveal>
            );
          })}
        </ul>
      </div>
    </section>
  );
}
