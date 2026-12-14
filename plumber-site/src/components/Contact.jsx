import { AnimatePresence, motion } from "framer-motion";
import { ArrowRight, ChevronDown, CircleAlert, CircleCheck, Clock, LoaderCircle, Mail, MapPin, Phone, Send } from "lucide-react";
import { useRef, useState } from "react";
import site, { img } from "../config.js";
import { services } from "../content.js";
import { Logo, Reveal, SectionHeading, SocialIcons } from "./ui.jsx";

const YEAR = new Date().getFullYear();
const empty = { name: "", email: "", phone: "", message: "" };

function validate(v) {
  const e = {};
  if (v.name.trim().length < 2) e.name = "Please enter your full name.";
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.email.trim())) e.email = "Please enter a valid email address.";
  const digits = v.phone.replace(/\D/g, "");
  if (digits.length < 10 || digits.length > 11) e.phone = "Please enter a 10-digit phone number.";
  if (!v.service) e.service = "Please choose the service you need.";
  if (v.message.trim().length < 10) e.message = "Please describe the problem in a few words (10+ characters).";
  return e;
}

function Field({ id, label, error, children }) {
  return (
    <div>
      <label htmlFor={id} className="mb-2 block text-sm font-bold text-ink">
        {label} <span className="text-aqua-600" aria-hidden="true">*</span>
      </label>
      {children}
      <AnimatePresence>
        {error && (
          <motion.p id={`${id}-error`} initial={{ opacity: 0, y: -4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }} className="mt-1.5 flex items-center gap-1.5 text-sm font-semibold text-red-600">
            <CircleAlert className="h-4 w-4" aria-hidden="true" /> {error}
          </motion.p>
        )}
      </AnimatePresence>
    </div>
  );
}

export function Contact({ service, setService }) {
  const [values, setValues] = useState(empty);
  const [errors, setErrors] = useState({});
  const [touched, setTouched] = useState(false);
  const [status, setStatus] = useState("idle");
  const formRef = useRef(null);

  const all = { ...values, service };
  const set = (k) => (e) => {
    const next = { ...values, [k]: e.target.value };
    setValues(next);
    if (touched) setErrors(validate({ ...next, service }));
  };

  const onSubmit = (e) => {
    e.preventDefault();
    setTouched(true);
    const errs = validate(all);
    setErrors(errs);
    if (Object.keys(errs).length) {
      setStatus("error");
      const first = formRef.current?.querySelector(`#${Object.keys(errs)[0]}`);
      first?.focus();
      return;
    }
    setStatus("sending");
    setTimeout(() => setStatus("success"), 1100);
  };

  const reset = () => {
    setValues(empty);
    setService("");
    setErrors({});
    setTouched(false);
    setStatus("idle");
  };

  const input = (k) =>
    `w-full rounded-2xl border bg-white px-4 py-3.5 text-ink placeholder:text-navy-900/35 transition-all outline-none focus:border-aqua focus:ring-4 focus:ring-aqua/20 ${
      errors[k] ? "border-red-400" : "border-line"
    }`;
  const aria = (k) => ({ "aria-invalid": !!errors[k], "aria-describedby": errors[k] ? `${k}-error` : undefined });

  return (
    <section id="contact" className="bg-mist py-24 sm:py-32">
      <div className="container-x grid gap-12 lg:grid-cols-[0.9fr_1.1fr] lg:gap-16">
        <div>
          <SectionHeading
            eyebrow="Contact us"
            title={
              <>
                Get your free estimate <span className="text-aqua-600 italic">today.</span>
              </>
            }
            text="Tell us what's going on and we'll get back to you with honest advice and a clear price. For emergencies, please call instead."
          />
          <Reveal delay={0.2} className="mt-10 space-y-4">
            {[
              [Phone, "Call us", site.phone, site.phoneHref],
              site.email && [Mail, "Email us", site.email, `mailto:${site.email}`],
              [MapPin, "Service area", `${site.location} & surrounding areas`, null],
              [Clock, "Hours", site.hours.map((h) => <span key={h[0]} className="block">{h.join(": ")}</span>), null],
            ]
              .filter(Boolean)
              .map(([Icon, label, value, href]) => {
                const Comp = href ? "a" : "div";
                return (
                  <Comp key={label} {...(href ? { href } : {})} className="group flex items-center gap-4 rounded-2xl bg-white p-4 shadow-sm transition-all duration-300 hover:shadow-lg">
                    <span className="grid h-12 w-12 shrink-0 place-items-center rounded-xl bg-ink text-aqua transition-transform duration-300 group-hover:scale-110">
                      <Icon className="h-5 w-5" aria-hidden="true" />
                    </span>
                    <span>
                      <span className="block text-xs font-bold tracking-widest text-navy-900/45 uppercase">{label}</span>
                      <span className="block font-bold break-words text-ink">{value}</span>
                    </span>
                  </Comp>
                );
              })}
          </Reveal>
        </div>

        <Reveal delay={0.1}>
          <div className="relative overflow-hidden rounded-[2rem] bg-white p-6 shadow-xl shadow-ink/5 sm:p-10">
            <AnimatePresence mode="wait">
              {status === "success" ? (
                <motion.div key="ok" initial={{ opacity: 0, scale: 0.96 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0 }} className="flex min-h-[30rem] flex-col items-center justify-center text-center" role="status">
                  <motion.span initial={{ scale: 0 }} animate={{ scale: 1 }} transition={{ type: "spring", stiffness: 260, damping: 16, delay: 0.1 }} className="grid h-20 w-20 place-items-center rounded-full bg-aqua text-ink">
                    <CircleCheck className="h-10 w-10" aria-hidden="true" />
                  </motion.span>
                  <h3 className="heading mt-6 text-3xl text-ink">Thanks, {values.name.split(" ")[0]}!</h3>
                  <p className="mt-3 max-w-sm leading-relaxed text-navy-900/65">Your request for <strong>{service}</strong> passed all checks.</p>
                  <p className="mt-4 max-w-sm rounded-2xl bg-mist px-4 py-3 text-sm font-semibold text-navy-900/70">
                    This is a demo website, so the form is not connected yet and nothing was sent. For service today, please call{" "}
                    <a className="text-aqua-600 underline" href={site.phoneHref}>
                      {site.phone}
                    </a>
                    .
                  </p>
                  <button type="button" onClick={reset} className="btn btn-outline mt-8">
                    Send another request
                  </button>
                </motion.div>
              ) : (
                <motion.form key="form" ref={formRef} onSubmit={onSubmit} noValidate exit={{ opacity: 0 }} className="grid gap-5 sm:grid-cols-2">
                  <AnimatePresence>
                    {status === "error" && Object.keys(errors).length > 0 && (
                      <motion.div
                        role="alert"
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: "auto" }}
                        exit={{ opacity: 0, height: 0 }}
                        className="overflow-hidden sm:col-span-2"
                      >
                        <p className="flex items-center gap-2 rounded-2xl bg-red-50 px-4 py-3 text-sm font-semibold text-red-700">
                          <CircleAlert className="h-5 w-5 shrink-0" aria-hidden="true" /> Please fix the highlighted fields and try again.
                        </p>
                      </motion.div>
                    )}
                  </AnimatePresence>
                  <Field id="name" label="Full name" error={errors.name}>
                    <input id="name" autoComplete="name" value={values.name} onChange={set("name")} placeholder="Jane Smith" className={input("name")} {...aria("name")} />
                  </Field>
                  <Field id="email" label="Email" error={errors.email}>
                    <input id="email" type="email" autoComplete="email" value={values.email} onChange={set("email")} placeholder="jane@example.com" className={input("email")} {...aria("email")} />
                  </Field>
                  <Field id="phone" label="Phone" error={errors.phone}>
                    <input id="phone" type="tel" autoComplete="tel" value={values.phone} onChange={set("phone")} placeholder="(555) 123-4567" className={input("phone")} {...aria("phone")} />
                  </Field>
                  <Field id="service" label="Service needed" error={errors.service}>
                    <div className="relative">
                    <select
                      id="service"
                      value={service}
                      onChange={(e) => {
                        setService(e.target.value);
                        if (touched) setErrors(validate({ ...values, service: e.target.value }));
                      }}
                      className={`${input("service")} appearance-none pr-10`}
                      {...aria("service")}
                    >
                      <option value="">Select a service</option>
                      {services.map((s) => (
                        <option key={s.title}>{s.title}</option>
                      ))}
                      <option>Something else</option>
                    </select>
                    <ChevronDown className="pointer-events-none absolute top-1/2 right-4 h-5 w-5 -translate-y-1/2 text-ink" aria-hidden="true" />
                    </div>
                  </Field>
                  <div className="sm:col-span-2">
                    <Field id="message" label="How can we help?" error={errors.message}>
                      <textarea id="message" rows={5} value={values.message} onChange={set("message")} placeholder="Describe the problem, when it started, and anything you've already tried." className={`${input("message")} resize-y`} {...aria("message")} />
                    </Field>
                  </div>
                  <div className="flex flex-col gap-4 sm:col-span-2 sm:flex-row sm:items-center sm:justify-between">
                    <p className="text-xs text-navy-900/50">Demo form: submissions are validated but not sent.</p>
                    <button type="submit" disabled={status === "sending"} className="btn btn-dark group px-8 py-4 text-base disabled:opacity-70">
                      {status === "sending" ? (
                        <>
                          <LoaderCircle className="h-5 w-5 animate-spin" aria-hidden="true" /> Sending...
                        </>
                      ) : (
                        <>
                          Request my estimate <Send className="h-4 w-4 transition-transform group-hover:translate-x-1 group-hover:-translate-y-1" aria-hidden="true" />
                        </>
                      )}
                    </button>
                  </div>
                </motion.form>
              )}
            </AnimatePresence>
          </div>
        </Reveal>
      </div>
    </section>
  );
}

export function FinalCTA() {
  return (
    <section aria-labelledby="final-title" className="bg-mist px-3 pb-3 sm:px-6 sm:pb-6">
      <div className="relative isolate overflow-hidden rounded-[2rem] sm:rounded-[2.5rem]">
        <img src={img("house")} alt="Modern family home at dusk with warm lights on" loading="lazy" className="absolute inset-0 -z-20 h-full w-full object-cover" />
        <div className="absolute inset-0 -z-10 bg-gradient-to-r from-ink/95 via-ink/80 to-ink/30" />
        <div className="container-x py-24 sm:py-32">
          <Reveal>
            <p className="eyebrow text-aqua">Ready when you are</p>
          </Reveal>
          <Reveal delay={0.1}>
            <h2 id="final-title" className="heading mt-5 max-w-3xl text-4xl leading-[1.02] text-white sm:text-6xl">
              Let&apos;s keep your home&apos;s water flowing <span className="text-aqua italic">the way it should.</span>
            </h2>
          </Reveal>
          <Reveal delay={0.2}>
            <p className="mt-6 max-w-xl text-lg text-white/70">Schedule your plumbing service today and see why your neighbors in {site.city} call us first.</p>
          </Reveal>
          <Reveal delay={0.3} className="mt-10 flex flex-col gap-3 sm:flex-row">
            <a href="#contact" className="btn btn-aqua group px-7 py-4 text-base">
              Schedule service <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1" aria-hidden="true" />
            </a>
            <a href={site.phoneHref} className="btn btn-ghost px-7 py-4 text-base">
              <Phone className="h-4 w-4" aria-hidden="true" /> {site.phone}
            </a>
          </Reveal>
        </div>
      </div>
    </section>
  );
}

export function Footer() {

  const nav = [
    ["Home", "#top"],
    ["Services", "#services"],
    ["About Us", "#about"],
    ["Reviews", "#reviews"],
    ["FAQ", "#faq"],
    ["Contact", "#contact"],
  ];
  return (
    <footer className="bg-ink pt-20 text-white/70">
      <div className="container-x grid gap-12 sm:grid-cols-2 lg:grid-cols-[1.4fr_0.8fr_1.1fr_1.2fr]">
        <div>
          <Logo light />
          <p className="mt-5 max-w-xs text-sm leading-relaxed">Licensed, insured and locally trusted plumbing for homes and businesses across {site.location}.</p>
          <SocialIcons className="mt-6" />
        </div>
        <nav aria-label="Footer">
          <h3 className="text-sm font-bold tracking-widest text-white uppercase">Quick links</h3>
          <ul className="mt-5 space-y-3 text-sm">
            {nav.map(([l, h]) => (
              <li key={l}>
                <a href={h} className="transition-colors hover:text-aqua">
                  {l}
                </a>
              </li>
            ))}
          </ul>
        </nav>
        <div>
          <h3 className="text-sm font-bold tracking-widest text-white uppercase">Services</h3>
          <ul className="mt-5 space-y-3 text-sm">
            {services.map((s) => (
              <li key={s.title}>
                <a href="#services" className="transition-colors hover:text-aqua">
                  {s.title}
                </a>
              </li>
            ))}
          </ul>
        </div>
        <div>
          <h3 className="text-sm font-bold tracking-widest text-white uppercase">Contact &amp; hours</h3>
          <ul className="mt-5 space-y-3 text-sm">
            <li>
              <a href={site.phoneHref} className="font-display text-2xl font-semibold text-white hover:text-aqua">
                {site.phone}
              </a>
            </li>
            {site.email && (
              <li>
                <a href={`mailto:${site.email}`} className="break-all hover:text-aqua">
                  {site.email}
                </a>
              </li>
            )}
            {site.address && <li>{site.address}</li>}
            {site.hours.map(([d, h]) => (
              <li key={d} className="flex justify-between gap-4 border-b border-white/10 pb-2">
                <span>{d}</span>
                <span className="text-right text-white">{h}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      <div className="container-x mt-14">
        <div className="rounded-2xl border border-white/10 p-5 text-sm">
          <span className="font-bold text-white">Service areas: </span>
          {site.serviceAreas.join(" · ")}
        </div>
      </div>

      <div className="container-x mt-10 flex flex-col gap-3 border-t border-white/10 py-8 text-xs sm:flex-row sm:items-center sm:justify-between">
        <p>
          &copy; {YEAR} {site.fullName}. All rights reserved.
        </p>
        {site.credit && <p className="text-white/50">{site.credit}</p>}
      </div>
    </footer>
  );
}
