export function HowItWorksPage() {
  const steps = [
    { step: '01', title: 'Farmer & Farm Verification', desc: 'Agricultural Officers verify farmer identity, land records, and bank settlement details.' },
    { step: '02', title: 'Quality Inspection & Listing', desc: 'Produce is graded by certified Quality Inspectors before going live on the marketplace.' },
    { step: '03', title: 'Discovery, Bidding & Auctions', desc: 'Buyers purchase directly, negotiate counter-offers, or compete in live atomic auctions.' },
    { step: '04', title: 'Protected Payment & Logistics', desc: 'Orders reserve stock automatically. Payments are verified idempotently with tracked delivery.' },
    { step: '05', title: 'Settlement & Reputation', desc: 'Finance Managers settle farmer payouts after commission deduction, and buyers submit verified reviews.' },
  ];

  return (
    <div className="mx-auto max-w-5xl px-4 py-12 sm:px-6 lg:px-8">
      <h1 className="text-3xl font-bold text-soil-900">How Farm2Market Works</h1>
      <p className="mt-2 text-soil-700">A transparent five-stage lifecycle from harvest to direct farmer settlement.</p>
      <div className="mt-8 space-y-4">
        {steps.map((s) => (
          <div key={s.step} className="card p-5 flex gap-4 items-start">
            <span className="text-2xl font-bold text-harvest-500">{s.step}</span>
            <div>
              <h2 className="text-base font-semibold text-soil-900">{s.title}</h2>
              <p className="mt-1 text-sm text-soil-700">{s.desc}</p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export function AboutPage() {
  return (
    <div className="mx-auto max-w-4xl px-4 py-12 sm:px-6 lg:px-8 space-y-4">
      <h1 className="text-3xl font-bold text-soil-900">About Farm2Market</h1>
      <p className="text-sm text-soil-700 leading-relaxed">
        Farm2Market eliminates unnecessary intermediaries across Indian agricultural supply chains by giving farmers direct digital access to retailers, wholesalers, distributors, restaurants, and individual consumers.
      </p>
      <p className="text-sm text-soil-700 leading-relaxed">
        Built with enterprise RBAC covering 14 distinct roles, atomic inventory reservation, idempotent sandbox payments, and full audit logging.
      </p>
    </div>
  );
}

export function ContactPage() {
  return (
    <div className="mx-auto max-w-3xl px-4 py-12 sm:px-6 lg:px-8">
      <div className="card p-8 space-y-4">
        <h1 className="text-2xl font-bold text-soil-900">Contact Farm2Market Support</h1>
        <p className="text-sm text-soil-700">Reach our operations and dispute resolution desk.</p>
        <div className="grid gap-3 text-sm text-soil-900 pt-2">
          <div><strong>Operations Email:</strong> support@farm2market.in</div>
          <div><strong>Headquarters:</strong> Pune, Maharashtra, India</div>
          <div><strong>Currency & Region:</strong> INR (₹) • Pan-India Agricultural Network</div>
        </div>
      </div>
    </div>
  );
}
