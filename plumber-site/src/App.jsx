import { MotionConfig } from "framer-motion";
import { useState } from "react";
import { Contact, FinalCTA, Footer } from "./components/Contact.jsx";
import { AnnouncementBar, Navbar } from "./components/Header.jsx";
import Hero from "./components/Hero.jsx";
import { FAQ, Testimonials } from "./components/Reviews.jsx";
import { About, EmergencyCTA, Process, WhyUs } from "./components/Sections.jsx";
import { Services, TrustBar } from "./components/Services.jsx";

export default function App() {
  const [service, setService] = useState("");
  return (
    <MotionConfig reducedMotion="user">
      <a href="#main" className="sr-only z-[60] rounded-full bg-aqua px-4 py-2 font-bold text-ink focus:not-sr-only focus:fixed focus:top-3 focus:left-3">
        Skip to content
      </a>
      <AnnouncementBar />
      <Navbar />
      <main id="main">
        <Hero />
        <TrustBar />
        <Services onSelect={setService} />
        <WhyUs />
        <EmergencyCTA />
        <About />
        <Process />
        <Testimonials />
        <FAQ />
        <Contact service={service} setService={setService} />
        <FinalCTA />
      </main>
      <Footer />
    </MotionConfig>
  );
}
