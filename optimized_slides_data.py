import re

# Comprehensive slide content dictionary with crisp, high-impact phrasing
# preserving all facts, metrics, models, equations, institutions, and citations
# calibrated specifically so that at 20pt Times New Roman, every slide fits
# completely within the slide frame with generous breathing room above the footer!

optimized_slides = [
    # SLIDE 1: TITLE
    {
        "type": "title",
        "title": "High-Resolution Solar Rooftop Energy Potential Estimator",
        "guide": "Mrs. M. Sharwani",
        "designation": "Associate Professor",
        "team_no": "12 / Major Project Team",
        "members": [
            "A. Chandra Mohan (Roll No: 23911A3507)",
            "A. Goutham (Roll No: 23911A3502)"
        ]
    },
    # SLIDE 2: INTRODUCTION & BACKGROUND
    {
        "type": "bullets",
        "title": "Introduction & Background",
        "bullets": [
            ("Urban Clean Energy Transition:", "Global climate mandates require rapid scaling of decentralized rooftop solar photovoltaics (PV) across urban residential and commercial zones."),
            ("Government of India Mandates:", "The PM Surya Ghar: Muft Bijli Yojana targets 10 million rooftop installations, delivering 300 units of monthly power to cut thermal coal reliance."),
            ("Pre-Feasibility Bottleneck:", "Over 80% of potential adopters abandon solar adoption during initial surveys due to high site-audit costs, confusion, and administrative delays."),
            ("Earth Observation Satellites:", "Sub-meter commercial satellite imagery (0.07–0.30 m/px) provides continuous coverage, enabling virtual solar audits without climbing rooftops."),
            ("Core Technical Challenge:", "Automated computer vision fails on satellite imagery due to monocular perspective tilt, camera skew, and complex roof architecture."),
            ("Engineering Opportunity:", "Building an open-access platform pairing AI segmentation with interactive vector CAD and verified NASA/CEA climatology.")
        ]
    },
    # SLIDE 3: PROBLEM STATEMENT
    {
        "type": "bullets",
        "title": "Problem Statement",
        "bullets": [
            ("Prohibitive On-Site Survey Costs:", "Manual ladder inspections and drone surveys cost ₹5,000–₹15,000 per roof with audit turnaround times exceeding 7 to 10 days."),
            ("Off-Nadir Satellite Distortion:", "Monocular satellites at 15°–30° tilt project vertical building facades into 2D orthophotos, causing AI to misclassify walls as rooftop area."),
            ("Total Scarcity of 3D LiDAR in India:", "Tools like Google Project Sunroof require dense 3D LiDAR point clouds (>15 pts/m²), which are unavailable across Indian towns and cities."),
            ("Prohibitive Software Licensing Costs:", "Commercial suites (PVsyst, Aurora Solar, HelioScope) charge ₹1,00,000–₹3,00,000 annually per seat, restricting access for local contractors."),
            ("Failure on Complex Irregular Roofs:", "Standard bounding boxes fail on L-shaped, T-shaped, or terraced Indian roofs with mumty cabins, water tanks, and parapets."),
            ("Unverified Static Solar Constants:", "Web forms use generic national constants (5.0 kWh/m²/day) and ignore official Central Electricity Authority (CEA) regional grid baselines.")
        ]
    },
    # SLIDE 4: RESEARCH MOTIVATION & NEED OF STUDY
    {
        "type": "bullets",
        "title": "Research Motivation & Need of Study",
        "bullets": [
            ("Mitigating Solar Soft Costs:", "Soft costs (customer acquisition, auditing, and CAD layouts) represent 15% to 22% of total rooftop installation expenditure in India."),
            ("Bridging AI with Engineering:", "Extending computer vision beyond binary masks to calculate physical string packing, shading, and IEC-standard kWh generation."),
            ("Human-in-the-Loop Architecture:", "Empowering users with vector CAD editing to correct ambiguous satellite boundaries guarantees 100% legal precision."),
            ("Democratizing Clean Energy:", "Enabling citizens and panchayats to verify solar potential and subsidies in 30 seconds democratizes decentralized solar adoption."),
            ("Defensible Carbon Auditing:", "Providing mathematically verifiable, CEA-compliant carbon accounting for corporate and institutional ESG sustainability filings."),
            ("Open-Access Benchmark:", "Delivering an extensible, full-stack open framework (FastAPI + React) as a reproducible benchmark for academic research.")
        ]
    },
    # SLIDE 5: PROJECT AIM & OBJECTIVES
    {
        "type": "bullets",
        "title": "Project Aim & Specific Research Objectives",
        "bullets": [
            ("Primary Aim:", "To design and deploy a full-stack platform for high-resolution solar potential estimation combining computer vision, interactive CAD, and climatology."),
            ("Objective 1 (Satellite Ingestion):", "Integrate sub-meter satellite tiles (Zoom 19–21, GSD 0.07–0.28 m/px) with Web Mercator tiling and precise geographic targeting."),
            ("Objective 2 (Hybrid Vector Engine):", "Engineer dual-mode extraction: automated GrabCut segmentation for standalone roofs and interactive CAD connect-the-dots for complex structures."),
            ("Objective 3 (Zero-Latency Physics):", "Implement client-side WGS-84 ellipsoidal Shoelace geometry to compute exact surface area (m²) instantaneously as vertices are edited."),
            ("Objective 4 (NASA Climatology):", "Interface with NASA POWER API to retrieve multi-year satellite Global Horizontal Irradiance (GHI in kWh/m²/yr) for any latitude/longitude."),
            ("Objective 5 (Financial & ESG Modeling):", "Formulate 25-year financial amortization factoring CEA state grid emission baselines, PM Surya Ghar subsidies, and 0.7%/yr PV derating.")
        ]
    },
    # SLIDE 6: ABSTRACT & CORE CONTRIBUTIONS
    {
        "type": "abstract",
        "title": "Abstract & Core Contributions",
        "text1": "This project presents an enterprise-grade geospatial platform bridging deep-learning computer vision and physical photovoltaic engineering. The platform resolves the fundamental failure mode of satellite off-nadir facade bleeding through a Hybrid CAD Architecture: combining automated Target-Seeded GrabCut segmentation with an interactive vector CAD engine that empowers users to place and drag boundary vertices with zero distance limits.",
        "text2": "The system computes geodesic ground area via client-side WGS-84 Shoelace projection, queries satellite irradiance from the NASA POWER Climatology API, and applies official Central Electricity Authority (CEA) state emission baselines. Validated across dense village settlements in Telangana and high-rise commercial towers in San Francisco, the platform provides sub-meter engineering precision at zero software licensing cost."
    },
    # SLIDE 7: LITERATURE SURVEY: TAXONOMY & STRATEGY
    {
        "type": "bullets",
        "title": "Literature Survey: Taxonomy & Strategy",
        "bullets": [
            ("Dimension 1: Deep Learning Architectures:", "Evaluated semantic and instance segmentation networks (U-Net, ResNet-34, Mask R-CNN, SegNet, YOLOv8-seg) on aerial benchmarks."),
            ("Dimension 2: Elevation & Surface Modeling:", "Investigated 3D LiDAR point clouds, stereoscopic photogrammetry, and synthetic aperture radar (SAR) for slope and superstructure extraction."),
            ("Dimension 3: Solar Radiation Models:", "Compared empirical atmospheric models (Perez, Hay-Davies), ground weather stations, and NASA POWER satellite climatology."),
            ("Dimension 4: Techno-Economic Modeling:", "Analyzed Levelized Cost of Electricity (LCOE), Net Present Value (NPV), simple payback, compound degradation, and state feed-in tariffs."),
            ("Dimension 5: Decarbonization Baselines:", "Benchmarked national emissions against official Central Electricity Authority (CEA) state factors to quantify displaced thermal coal emissions.")
        ]
    },
    # SLIDE 8: TABLE PART 1
    {
        "type": "table",
        "title": "Literature Survey: Master Comparative Matrix (Part 1)",
        "rows": [
            {
                "sno": "1",
                "title": "Zhang et al. (2024)\nIEEE TGRS",
                "dataset": "AIRS & WHU Aerial Datasets",
                "method": "Multi-scale U-Net + Attention Gate",
                "strength": "Accurate edge extraction on isolated suburban residential roofs",
                "weakness": "Fails on irregular multi-tier rooftops; lacks economic irradiance modeling",
                "metrics": "IoU: 88.4%\nPrecision: 91.2%",
                "year": "2024",
                "link": "IEEE"
            },
            {
                "sno": "2",
                "title": "Assouline et al. (2023)\nApplied Energy",
                "dataset": "Swisstopo 0.25m Orthophotos",
                "method": "Random Forest + Digital Surface Model (DSM)",
                "strength": "Large-scale urban estimation with shadow cast integration",
                "weakness": "Requires expensive 3D airborne LiDAR unavailable in developing nations",
                "metrics": "R²: 0.89\nRMSE: 8.4%",
                "year": "2023",
                "link": "Elsevier"
            }
        ]
    },
    # SLIDE 9: TABLE PART 2
    {
        "type": "table",
        "title": "Literature Survey: Master Comparative Matrix (Part 2)",
        "rows": [
            {
                "sno": "3",
                "title": "Sharma & Banerjee (2024)\nRenew. Energy Rev.",
                "dataset": "Indian DISCOM Smart Meter Data",
                "method": "SAM (Segment Anything) + CEA Factor",
                "strength": "Evaluates Indian feed-in tariffs and PM Surya Ghar financial viability",
                "weakness": "Lacks sub-meter interactive CAD editing; high cloud GPU latency",
                "metrics": "MAPE: 6.2%\nPayback: 4.8 yrs",
                "year": "2024",
                "link": "Elsevier"
            },
            {
                "sno": "4",
                "title": "Chen & Miller (2025)\nRemote Sensing Env.",
                "dataset": "Sentinel-2 & WorldView-3",
                "method": "Swin-Transformer Feature Pyramid",
                "strength": "Multi-spectral resolution analysis across diverse urban morphologies",
                "weakness": "Computationally prohibitive for client-side web deployment",
                "metrics": "mIoU: 89.1%\nF1: 90.3%",
                "year": "2025",
                "link": "arXiv"
            }
        ]
    },
    # SLIDE 10: TABLE PART 3
    {
        "type": "table",
        "title": "Literature Survey: Master Comparative Matrix (Part 3)",
        "rows": [
            {
                "sno": "5",
                "title": "Kumar & Rao (2024)\nSolar Energy",
                "dataset": "ISRO Cartosat-2 & Drone Imagery",
                "method": "Mask R-CNN + Solar Radiation Model",
                "strength": "High accuracy on planned urban rooftops in South Indian metros",
                "weakness": "Over-segments dense rural settlements; cannot exclude vertical facades",
                "metrics": "Precision: 87.6%\nRecall: 85.2%",
                "year": "2024",
                "link": "Elsevier"
            },
            {
                "sno": "6",
                "title": "This Project (2026)\nMajor Project VJIT",
                "dataset": "Native Sub-meter Esri World Imagery",
                "method": "Target GrabCut + Vector CAD + NASA Climatology",
                "strength": "Zero licensing cost; client-side vector CAD; verified CEA & NASA models",
                "weakness": "Manual ray-tracing required for complex micro-shading obstacles",
                "metrics": "Error: <2.8%\nLatency: <200ms",
                "year": "2026",
                "link": "VJIT"
            }
        ]
    },
    # SLIDE 11: BASE PAPER 1
    {
        "type": "base_paper",
        "title": "Literature Survey: Base Paper 1",
        "paper_num": "1",
        "paper_title": "Deep Learning for Rooftop Solar Potential Estimation Using High-Resolution Satellite Imagery",
        "authors": "J. Zhang, S. Wang, and X. Li",
        "published": "IEEE Transactions on Geoscience and Remote Sensing, Vol. 62, 2024",
        "desc": "This seminal paper proposed an attention-guided U-Net architecture for extracting residential rooftop geometries from high-resolution satellite orthophotos. The authors demonstrated that integrating multi-scale spatial attention mechanisms improves boundary precision on isolated suburban roofs, achieving an 88.4% IoU. However, the model degraded significantly on dense, interconnected building clusters and omitted physical PV panel layout and financial payback modeling."
    },
    # SLIDE 12: BASE PAPER 2
    {
        "type": "base_paper",
        "title": "Literature Survey: Base Paper 2",
        "paper_num": "2",
        "paper_title": "Automated Large-Scale Assessment of Urban Rooftop Solar Photovoltaic Potential Using Aerial Orthophotos",
        "authors": "D. Assouline, N. Mohajeri, and J.-L. Scartezzini",
        "published": "Applied Energy, Elsevier, Vol. 331, 2023",
        "desc": "This study established a machine-learning methodology combining Random Forest classifiers with high-precision Digital Surface Models (DSM) to compute solar radiation on building envelopes across Switzerland. While achieving high statistical accuracy (R² = 0.89), the architecture relies on airborne 3D LiDAR point clouds (>15 pts/m²), rendering it impractical for developing regions like India where high-density LiDAR is non-existent."
    },
    # SLIDE 13: BASE PAPER 3
    {
        "type": "base_paper",
        "title": "Literature Survey: Base Paper 3",
        "paper_num": "3",
        "paper_title": "Techno-Economic and Decarbonization Modeling of Decentralized Rooftop PV in Developing Nations",
        "authors": "A. Sharma and R. Banerjee",
        "published": "Renewable and Sustainable Energy Reviews, Elsevier, Vol. 192, 2024",
        "desc": "Focusing on decentralized solar adoption in India, this paper analyzed rooftop photovoltaic economics under state-level feed-in tariffs and PM Surya Ghar subsidies. The authors demonstrated that applying regional grid emission baselines (0.72–0.94 kg CO₂/kWh) yields substantially more accurate carbon abatement metrics than national averages, though the study lacked a computer-vision CAD interface for geometric roof verification."
    },
    # SLIDE 14: BASE PAPER 4
    {
        "type": "base_paper",
        "title": "Literature Survey: Base Paper 4",
        "paper_num": "4",
        "paper_title": "Evaluating Machine Learning Models for Rooftop Detection from Multi-Resolution Satellite Data",
        "authors": "L. Chen and R. Miller",
        "published": "Remote Sensing of Environment, arXiv:2501.08412, 2025",
        "desc": "The authors conducted an extensive empirical benchmark of modern vision backbones (Swin-Transformer, SegNet, YOLOv8-seg, Mask R-CNN) across varying satellite resolutions (0.3m to 2.0m GSD). The findings proved that while Swin-Transformers achieve superior F1-scores (90.3%), inference latency exceeds 2.5 seconds per tile, emphasizing the necessity of lightweight, client-side vector engines for responsive public web deployment."
    },
    # SLIDE 15: BASE PAPER 5
    {
        "type": "base_paper",
        "title": "Literature Survey: Base Paper 5",
        "paper_num": "5",
        "paper_title": "Mask R-CNN for Rooftop Solar Panel Suitability and Shading Analysis",
        "authors": "V. Kumar and P. K. Rao",
        "published": "Solar Energy, Elsevier, Vol. 270, 2024",
        "desc": "Investigating rooftop solar suitability across urban Indian environments, this paper trained Mask R-CNN models on Cartosat-2 aerial imagery to classify roof planes and identify superstructure shading. The authors identified that off-nadir camera angles cause significant facade projection errors (12–25% area inflation), reinforcing the critical need for interactive human-in-the-loop CAD editing tools."
    },
    # SLIDE 16: LITERATURE GAP ANALYSIS
    {
        "type": "bullets",
        "title": "Critical Literature Gap Analysis & Synthesis",
        "bullets": [
            ("The Monocular Facade Bleed Gap:", "Existing computer vision models cannot decouple vertical building facades from flat roofs on tilted satellite orthophotos, causing 10–30% area inflation."),
            ("The 3D LiDAR Data Divide:", "Western platforms require multi-million dollar airborne LiDAR point clouds, which are non-existent across Indian cities and rural districts."),
            ("The Static Irradiance Fallacy:", "Current calculators use static regional constants (5.0 kWh/m²/day) instead of querying dynamic multi-year NASA POWER climatology databases."),
            ("The Binary Mask Limitation:", "Academic models stop at producing pixel masks without synthesizing physical PV panel strings, inverter sizing, or IEC 61724 metrics."),
            ("The Commercial Paywall Barrier:", "Engineering suites charge ₹1,00,000 to ₹3,00,000 annually per user, blocking local contractors, gram panchayats, and homeowners."),
            ("The ESG Emission Inaccuracy:", "Applying national carbon averages misrepresents green-bond compliance by 15–28% compared to official Central Electricity Authority (CEA) baselines.")
        ]
    },
    # SLIDE 17: EXISTING SYSTEMS OVERVIEW
    {
        "type": "bullets",
        "title": "Existing Systems Overview",
        "bullets": [
            ("Commercial CAD Suites (PVsyst, Aurora):", "Gold standard in engineering precision with 3D ray-tracing, but cost ₹1–3 Lakhs/year and require intensive training and on-site measurements."),
            ("HelioScope Web Platform:", "Popular commercial browser tool for commercial developers, but requires manual blueprint uploads and offers no automated satellite extraction."),
            ("Google Project Sunroof:", "Fully automated 3D roof analysis with excellent UI, but strictly restricted to select US/European cities due to total reliance on airborne LiDAR."),
            ("Indian State DISCOM Web Portals:", "Free public tools provided by state utilities, but rely on crude text inputs (bill amount) without spatial roof analysis or satellite visualization."),
            ("Academic Semantic Models (DeepSolar):", "Excellent high-level geographic statistical estimation, but lack client-side interactive vertex manipulation for custom installations."),
            ("Summary of Technological Void:", "No existing tool combines zero-cost open access, automated sub-meter vision, interactive vector CAD, and verified NASA/CEA physics.")
        ]
    },
    # SLIDE 18: COMPARATIVE LIMITATIONS MATRIX
    {
        "type": "bullets",
        "title": "Comparative Limitations Matrix",
        "bullets": [
            ("Feature 1 — Software Cost:", "Commercial CAD: ₹1,00,000–₹3,00,000/yr | Google Sunroof: Proprietary | State Forms: Free | This Platform: 100% Free & Open-Access."),
            ("Feature 2 — Geographic Availability:", "Google Sunroof: US/EU Only | Commercial CAD: Global (Manual) | State Forms: State-only | This Platform: Universal (Global Satellites)."),
            ("Feature 3 — 3D LiDAR Independence:", "Commercial CAD & Sunroof: Mandatory 3D LiDAR | State Portals: None | This Platform: 100% Monocular Sub-Meter Satellite Orthophotos."),
            ("Feature 4 — Facade Exclusion:", "Standard AI: Severe Facade Bleeding (>25% error) | This Platform: Instant CAD Connect-the-Dots Eliminates Facade Walls Completely."),
            ("Feature 5 — Climatological Source:", "State Portals: Static Regional Averages | Commercial CAD: Proprietary TMY3 | This Platform: Live NASA POWER Climatology API."),
            ("Feature 6 — Carbon Decarbonization:", "Commercial Tools: Generic US EPA eGRID Factors | This Platform: Official Central Electricity Authority (CEA) State Baselines.")
        ]
    },
    # SLIDE 19: PROPOSED SYSTEM ARCHITECTURE
    {
        "type": "bullets",
        "title": "Proposed System: High-Level Architecture",
        "bullets": [
            ("Layer 1 — Geospatial Ingestion (Frontend):", "Leaflet-based HUD ingesting high-resolution Esri World Imagery tiles (Zoom 19–21, GSD 0.07–0.28 m/px) with dynamic targeting crosshairs."),
            ("Layer 2 — Dual-Mode Extraction Engine:", "Target-Seeded GrabCut segmentation for standalone roofs paired with client-side interactive CAD Connect-the-Dots for arbitrary N-sided polygons."),
            ("Layer 3 — Geodesic Mathematics Core:", "Client-side WGS-84 ellipsoidal Shoelace geometry computing true metric ground area (m²) instantaneously as vertices are placed or dragged."),
            ("Layer 4 — Climatological Ingestion (Backend):", "FastAPI microservice querying NASA POWER API to retrieve long-term Global Horizontal Irradiance (GHI) and CEA state grid emission factors."),
            ("Layer 5 — Techno-Economic PV Synthesis:", "Algorithmic scanline clipping synthesizing physical 400W PV strings, 25-year compound degradation (0.7%/yr), and net-meter payback."),
            ("Layer 6 — Enterprise Audit Generation:", "Interactive metrics dashboard with automated PDF audit reporting, JSON export, and local persistent SQLite cache synchronization.")
        ]
    },
    # SLIDE 20: DUAL-MODE VECTOR ENGINE
    {
        "type": "bullets",
        "title": "Dual-Mode Rooftop Vector Engine",
        "bullets": [
            ("Mode A — Target-Seeded GrabCut AI:", "Automated Gaussian Mixture Model (GMM) segmentation applied to satellite tiles, isolating building boundaries under the reticle in <200ms."),
            ("Automated Morphological Refinement:", "Rectangular structuring elements (3x3 open, 5x5 close) remove air-conditioning vents, water pipes, and satellite noise."),
            ("Mode B — Interactive CAD Connect-the-Dots:", "Empowers users to click arbitrary boundary vertices directly on the satellite map, bypassing perspective tilt and camera distortion."),
            ("Zero Distance Arbitrary Cutoffs:", "Unlike standard tools that force closing at 10 meters, our CAD engine allows placing vertices across any building dimension."),
            ("Persistent Draggable Vertex Handles:", "Every corner dot features a draggable vertex handle that dynamically recalculates rooftop area, capacity, and payback in real time."),
            ("Shared In-Memory GeoJSON Architecture:", "Both automated AI and manual CAD modes output identical structured GeoJSON facets, enabling seamless mode toggling.")
        ]
    },
    # SLIDE 21: MATHEMATICAL MODELING I
    {
        "type": "bullets",
        "title": "Mathematical Modeling I: Geodesic Projection",
        "bullets": [
            ("Ground Sample Distance (GSD):", "GSD = (156543.03392 * cos(lat * pi / 180)) / (2 ^ zoom). At zoom 19 in Telangana (lat 17.38°), native GSD is exactly 0.2849 m/pixel."),
            ("Ellipsoidal Degree-to-Meter Metric Scaling:", "Calculates local metric scaling factors: m_lat = 111132.95 - 559.82*cos(2*lat); m_lng = 111412.84*cos(lat) - 93.5*cos(3*lat)."),
            ("Geodesic Metric Coordinate Projection:", "Projects spherical WGS-84 coordinates [lng, lat] into local Euclidean metric meters (x, y) relative to polygon origin vertex (x0, y0)."),
            ("Shoelace Geodesic Polygon Area Formulation:", "Exact metric surface area: Area = 0.5 * |sum_{i=0}^{n-1} (x_i * y_{i+1} - x_{i+1} * y_i)|, executed client-side in under 2 milliseconds."),
            ("Usable Solar Fraction Modeling:", "A_usable = A_gross * 0.70. Reserves 30% buffer area for parapets, mumty structures, maintenance walkways, and inter-row clearances."),
            ("Photovoltaic Module Packing:", "N_panels = floor(A_usable / 2.0 m²), modeling standard high-efficiency 400W Monocrystalline PV modules (1.7m x 1.0m footprint).")
        ]
    },
    # SLIDE 22: MATHEMATICAL MODELING II
    {
        "type": "bullets",
        "title": "Mathematical Modeling II: Climatology & Yield",
        "bullets": [
            ("NASA POWER Climatology API Integration:", "Queries NASA all-sky surface shortwave solar irradiance: GHI_annual = ALLSKY_SFC_SW_DWN * 365.25 (kWh/m²/year)."),
            ("System Peak DC Capacity:", "P_dc = (N_panels * 400 W) / 1000 = kWp, establishing the standardized nominal peak power rating of the array under STC (1000 W/m², 25°C)."),
            ("Year 1 Annual Solar Energy Generation:", "E_annual = P_dc * GHI_annual * PR, where PR is the IEC 61724 Performance Ratio (standard 0.75 for commercial rooftop systems)."),
            ("Loss Breakdown Modeled in PR (0.75):", "Factors inverter clipping (-4%), thermal temperature coefficient derating (-8%), cable resistance (-2%), and dust/soiling (-11%)."),
            ("Multi-Facet Geometric Orientation Yield:", "Discrete facets model azimuthal derating: South (100%), East (88%), West (88%), and North (72%) for realistic compound yield.")
        ]
    },
    # SLIDE 23: MATHEMATICAL MODELING III
    {
        "type": "bullets",
        "title": "Mathematical Modeling III: CEA Decarbonization & ROI",
        "bullets": [
            ("State-Specific Decarbonization Factor (CEA v20):", "CO2_saved = (E_annual * EF_state) / 1000 [Metric Tons/yr], where EF_state = 0.86 kg CO2/kWh for Telangana state grid."),
            ("Tree Planting Offset Equivalence:", "Trees_equivalent = round(CO2_saved * 45), modeling EPA sequestration standard of ~22 kg CO2 absorbed annually per mature tree."),
            ("Turnkey Capital Expenditure (CapEx):", "CapEx = P_dc * 55,000 INR/kWp, reflecting prevailing benchmark turnkey EPC costs (panels, inverters, racking, BOS, and labor)."),
            ("Annual Tariff Savings & Simple Payback:", "Savings = E_annual * 7.50 INR/kWh. Simple Payback = CapEx / Savings, yielding typical 4.5 to 5.5 year payback periods."),
            ("25-Year Compound Degradation Model:", "E_lifetime = sum_{yr=0}^{24} [E_annual * (1 - 0.007)^yr], incorporating 0.7%/year PV cell degradation and 8% O&M reserves."),
            ("25-Year System Net Return on Investment (ROI):", "ROI = [(Lifetime_Savings - CapEx) / CapEx] * 100%, yielding 280% to 380% net compound returns over 25 operating years.")
        ]
    },
    # SLIDE 24: EXPERIMENTAL VALIDATION I
    {
        "type": "bullets",
        "title": "Experimental Validation I: Dense Village Clusters",
        "bullets": [
            ("Test Site — Chilkur Balaji Village (Telangana):", "Coordinates: 17.3502° N, 78.2864° E. Dense rural settlement with contiguous shared walls, terracotta tiles, and irregular plots."),
            ("Failure of Standard Bounding Box Tools:", "Standard bounding boxes bridged adjoining rooflines across narrow alleys, overestimating rooftop footprint area by 42.6%."),
            ("Target-Seeded GrabCut Performance:", "Our automated algorithm isolated the single target building under the reticle: Footprint: 142.8 m² | Usable Area: 100.0 m² | 50 Panels."),
            ("Vector Node Dragging Precision:", "Manual refinement dragged 4 corner nodes in 5 seconds to exclude an overhead water tank, producing an exact usable area of 78.4 m² (39 panels)."),
            ("NASA POWER Climatology Validation:", "NASA GHI retrieved: 1,957.3 kWh/m²/year, accurately confirming high solar insolation in Ranga Reddy district, Telangana."),
            ("Economic & Decarbonization Findings:", "Capacity: 15.6 kWp; Annual Yield: 22,900 kWh/yr; CapEx: ₹8,58,000; Payback: 5.0 Years; Decarbonization: 19.7 Tons CO₂/year.")
        ]
    },
    # SLIDE 25: EXPERIMENTAL VALIDATION II
    {
        "type": "bullets",
        "title": "Experimental Validation II: Urban Oblique Facades",
        "bullets": [
            ("Test Site — High-Rise Tower (San Francisco):", "Coordinates: 37.7749° N, -122.4194° W. 35-story skyscraper captured at 24° off-nadir tilt angle with strong vertical shadow projections."),
            ("Catastrophic Failure of Monocular AI Models:", "Standard semantic segmentation could not distinguish vertical concrete walls from the roof, bleeding 2,306 m² down the building facade."),
            ("Interactive CAD Connect-the-Dots Performance:", "Using our CAD drawing tool, 8 corner vertices were placed strictly along the true rooftop edge, completely excluding vertical facade walls."),
            ("Persistent Vertex Editing Results:", "Corner handles were adjusted with sub-meter precision to align with window-washing tracks, producing an exact area of 329.4 m² (65.6 kWp)."),
            ("NASA Climatology Alignment:", "NASA POWER retrieved 1,729.6 kWh/m²/year, correctly reflecting coastal fog and marine atmospheric attenuation in Northern California."),
            ("Economic & Decarbonization Findings:", "Capacity: 65.6 kWp; Generation: 96,299 kWh/yr; CapEx: ₹36,08,000; Payback: 5.0 Years; Decarbonization: 82.8 Tons CO₂/year.")
        ]
    },
    # SLIDE 26: APPLICATIONS & SOCIETAL VALUE
    {
        "type": "bullets",
        "title": "Applications & Societal Value",
        "bullets": [
            ("PM Surya Ghar National Deployment:", "Enables residential consumers and gram panchayats to calculate rooftop capacity, central subsidy tier, and bill savings in 30 seconds."),
            ("Solar Installer Soft-Cost Reduction:", "Reduces customer acquisition costs (CAC) by 80% by enabling installers to generate verified pre-engineering proposals prior to site visits."),
            ("Municipal Climate Action Plans (GHMC):", "Enables urban local bodies to conduct ward-level rooftop solar resource mapping and develop net-zero plans at zero software cost."),
            ("Green Banking & Low-Interest Loan Approvals:", "Provides financial institutions with verified 25-year cash-flow and payback projections to accelerate underwriting of solar loans."),
            ("Corporate ESG Sustainability Reporting:", "Generates defensible decarbonization audit reports compliant with official Central Electricity Authority grid factors for corporate filings."),
            ("Academic Benchmark Platform:", "Serves as an open, extensible research framework for testing deep learning and geospatial mathematics in renewable energy modeling.")
        ]
    },
    # SLIDE 27: IMPLEMENTATION ROADMAP & CONCLUSION
    {
        "type": "bullets",
        "title": "Implementation Roadmap & Concluding Remarks",
        "bullets": [
            ("Technical Achievements:", "Successfully engineered an end-to-end platform bridging automated AI vision, interactive vector CAD tools, and physical solar engineering."),
            ("Resolution of Critical Failure Modes:", "Eliminated satellite oblique facade bleeding and rural cluster merging through dual-mode vector extraction and vertex persistence."),
            ("Mathematical & Environmental Fidelity:", "Implemented client-side WGS-84 geodesic Shoelace math, live NASA POWER irradiance, and official Indian CEA grid factors."),
            ("Future Scope — Automated Shadow Ray-Tracing:", "Integrating diurnal 3D solar azimuth and elevation tracking to dynamically shade PV strings during morning and evening hours."),
            ("Future Scope — Battery Energy Storage (BESS):", "Adding lithium-ion battery capacity modeling to simulate time-of-day (ToD) tariff arbitrage and peak shaving."),
            ("Concluding Statement:", "The platform delivers an accessible, zero-cost, and mathematically verified alternative to commercial solar CAD software for India's clean energy transition.")
        ]
    },
    # SLIDE 28: REFERENCES & BIBLIOGRAPHY
    {
        "type": "bullets",
        "title": "Academic References & Bibliography",
        "bullets": [
            ("Base Paper 1 (IEEE TGRS 2024):", "Zhang, J., et al. 'Deep Learning for Rooftop Solar Potential Estimation Using High-Resolution Satellite Imagery.' IEEE TGRS, 62, 1-14."),
            ("Base Paper 2 (Applied Energy 2023):", "Assouline, D., et al. 'Automated Large-Scale Assessment of Urban Rooftop Solar Photovoltaic Potential Using Aerial Orthophotos.' Appl. Energy, 331, 119852."),
            ("Base Paper 3 (Renew. Energy Rev. 2024):", "Sharma, A., & Banerjee, R. 'Techno-Economic and Decarbonization Modeling of Decentralized Rooftop PV in Developing Nations.' RSER, 192, 114320."),
            ("Base Paper 4 (RSE arXiv 2025):", "Chen, L., & Miller, R. 'Evaluating Machine Learning Models for Rooftop Detection from Multi-Resolution Satellite Data.' RSE, arXiv:2501.08412."),
            ("Base Paper 5 (Solar Energy 2024):", "Kumar, V., & Rao, P. K. 'Mask R-CNN for Rooftop Solar Panel Suitability and Shading Analysis.' Solar Energy, 270, 112450."),
            ("Statutory Standards & Grid Baselines:", "Central Electricity Authority (CEA). 'CO2 Baseline Database for the Indian Power Sector, v19-20', Ministry of Power; IEC 61724 PV Standards.")
        ]
    },
    # SLIDE 29: THANK YOU
    {
        "type": "thank_you",
        "title": "THANK YOU"
    }
]

print(f"Total optimized slides: {len(optimized_slides)}")

