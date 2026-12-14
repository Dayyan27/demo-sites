import { motion } from "framer-motion";
import { ArrowUpRight, BadgeDollarSign, ShieldCheck, ThumbsUp, Users } from "lucide-react";
import { img } from "../config.js";
import { services } from "../content.js";
import { SectionHeading } from "./ui.jsx";
import { rise, stagger } from "../motion.js";

const trust = [
  [ShieldCheck, "Licensed & Insured", "Fully licensed plumbers and liability coverage on every job."],
  [Users, "Experienced Technicians", "Skilled, background-checked pros who arrive prepared."],
  [BadgeDollarSign, "Upfront Pricing", "A clear, written price before any work begins."],
  [ThumbsUp, "Satisfaction Guaranteed", "We are not done until you are happy with the result."],
];

export function TrustBar() {
  return (
    <section aria-label="Why homeowners trust us" className="relative bg-ink pt-6 pb-16 sm:pt-10">
      <motion.ul
        initial="hidden"
        whileInView="show"
        viewport={{ once: true, amount: 0.3 }}
        variants={stagger}
        className="mx-auto grid w-[calc(100%-2.5rem)] max-w-[76rem] gap-px overflow-hidden rounded-3xl border border-white/10 bg-white/10 sm:w-[calc(100%-4rem)] sm:grid-cols-2 lg:grid-cols-4"
      >
        {trust.map(([Icon, title, text]) => (
          <motion.li key={title} variants={rise} className="group flex gap-4 bg-ink p-6 transition-colors duration-500 hover:bg-navy-900 sm:p-7">
            <span className="grid h-12 w-12 shrink-0 place-items-center rounded-2xl bg-aqua/10 text-aqua ring-1 ring-aqua/30 transition-all duration-500 group-hover:rotate-6 group-hover:bg-aqua group-hover:text-ink">
              <Icon className="h-6 w-6" aria-hidden="true" />
            </span>
            <div>
              <h3 className="font-bold text-white">{title}</h3>
              <p className="mt-1 text-sm leading-relaxed text-white/55">{text}</p>
            </div>
          </motion.li>
        ))}
      </motion.ul>

      <div className="mt-14 overflow-hidden" aria-hidden="true">
        <div className="animate-marquee flex w-max gap-10 whitespace-nowrap">
          {[...services, ...services].map((s, i) => (
            <span key={i} className="flex items-center gap-10 font-display text-4xl font-semibold text-white/15 italic sm:text-6xl">
              {s.title}
              <svg viewBox="0 0 24 24" className="h-6 w-6 fill-aqua/60">
                <path d="M12 2c-3 4.2-6 7.1-6 10.5a6 6 0 0 0 12 0C18 9.1 15 6.2 12 2Z" />
              </svg>
            </span>
          ))}
        </div>
      </div>
    </section>
  );
}

export function Services({ onSelect }) {
  return (
    <section id="services" className="relative rounded-t-[2.5rem] bg-mist py-24 sm:rounded-t-[3.5rem] sm:py-32">
      <div className="container-x">
        <div className="flex flex-col justify-between gap-8 lg:flex-row lg:items-end">
          <SectionHeading
            eyebrow="Our services"
            title={
              <>
                Complete plumbing care, <span className="text-aqua-600 italic">under one roof.</span>
              </>
            }
            text="Whatever is happening behind your walls or under your sink, our team has the tools, training and parts on hand to handle it properly."
          />
          <a href="#contact" className="btn btn-outline w-fit shrink-0">
            Request a service <ArrowUpRight className="h-4 w-4" aria-hidden="true" />
          </a>
        </div>

        <motion.ul
          initial="hidden"
          whileInView="show"
          viewport={{ once: true, amount: 0.1 }}
          variants={stagger}
          className="mt-14 grid gap-5 sm:grid-cols-2 lg:grid-cols-4"
        >
          {services.map((s, i) => (
            <motion.li key={s.title} variants={rise} className={[0, 3, 4, 7].includes(i) ? "lg:col-span-2" : ""}>
              <article className="group relative flex h-full min-h-[25rem] flex-col justify-end overflow-hidden rounded-[1.75rem] bg-ink text-white shadow-xl shadow-ink/10 transition-all duration-500 hover:-translate-y-2 hover:shadow-2xl hover:shadow-ink/25">
                <img
                  src={img(s.image)}
                  alt=""
                  loading="lazy"
                  className="absolute inset-0 h-full w-full object-cover opacity-80 transition-transform duration-[1.2s] ease-out group-hover:scale-110"
                />
                <div className="absolute inset-0 bg-gradient-to-t from-ink via-ink/70 to-ink/5 transition-opacity duration-500 group-hover:opacity-95" />
                <span className="absolute top-5 left-5 grid h-12 w-12 place-items-center rounded-2xl bg-white/15 text-white ring-1 ring-white/25 backdrop-blur-md transition-all duration-500 group-hover:bg-aqua group-hover:text-ink">
                  <s.icon className="h-6 w-6" aria-hidden="true" />
                </span>
                <span className="absolute top-6 right-6 font-display text-sm font-semibold text-white/50">0{i + 1}</span>
                <div className="relative p-6">
                  <h3 className="font-display text-2xl leading-tight font-semibold">{s.title}</h3>
                  <div className="grid transition-all duration-500 lg:grid-rows-[0fr] lg:opacity-0 lg:group-focus-within:grid-rows-[1fr] lg:group-focus-within:opacity-100 lg:group-hover:grid-rows-[1fr] lg:group-hover:opacity-100">
                    <p className="overflow-hidden pt-3 text-sm leading-relaxed text-white/75">{s.text}</p>
                  </div>
                  <a
                    href="#contact"
                    onClick={() => onSelect(s.title)}
                    className="mt-4 inline-flex items-center gap-2 text-sm font-bold text-aqua"
                    aria-label={`Learn more about ${s.title} and request service`}
                  >
                    Learn more
                    <span className="grid h-7 w-7 place-items-center rounded-full bg-aqua text-ink transition-transform duration-300 group-hover:rotate-45">
                      <ArrowUpRight className="h-4 w-4" aria-hidden="true" />
                    </span>
                  </a>
                </div>
              </article>
            </motion.li>
          ))}
        </motion.ul>
      </div>
    </section>
  );
}
