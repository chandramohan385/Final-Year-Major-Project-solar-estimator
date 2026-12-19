import os

# Central Electricity Authority, CO2 Baseline Database v22.0 (August 2026), Table S:
# weighted average for FY 2025-26 including renewables. CEA publishes one factor for the
# single Indian Grid that covers every state, so there are no state-wise values.
INDIA_GRID_CO2_FACTOR = 0.675  # kg CO2/kWh

class Settings:
    PROJECT_NAME: str = "High-Resolution Solar Rooftop Energy Potential Estimator"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Supabase Configuration
    SUPABASE_URL: str = os.getenv("SUPABASE_URL", "https://xyzcompany.supabase.co")
    SUPABASE_KEY: str = os.getenv("SUPABASE_KEY", "public-anon-key-placeholder")
    
    # Default Solar Modeling Constants
    DEFAULT_PANEL_EFFICIENCY: float = 0.20  # 20% standard monocrystalline PERC
    DEFAULT_MODULE_AREA_M2: float = 2.0     # ~2.0 m² per module
    DEFAULT_USABLE_RATIO: float = 0.70      # Large roofs: 70% active coverage ratio accounting for setbacks & tilt clearance
    DEFAULT_PERFORMANCE_RATIO: float = 0.75 # Inverter, thermal and wiring losses
    DEFAULT_ELECTRICITY_RATE: float = 7.50  # Average commercial/residential tariff in INR (₹/kWh)
    DEFAULT_COST_PER_KWP: float = 55000.0   # Industry benchmark ~₹50,000 to ₹60,000 per kWp installed
    DEFAULT_STATE: str = "Telangana"
    ANNUAL_DEGRADATION_RATE: float = 0.007  # 0.7%/year PV degradation standard
    
    # Imagery resolution at Zoom 18 (equator ~0.597 m/pixel)
    BASE_PIXEL_RESOLUTION_M: float = 0.597

settings = Settings()
