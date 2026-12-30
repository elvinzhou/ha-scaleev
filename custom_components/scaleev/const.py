"""Constants for the ScaleEV integration."""

DOMAIN = "scaleev"

DEFAULT_API_BASE = "https://api-scaleev.demo.scaletech.xyz"
NETWORK_HOST_SUFFIX = ".scaleev.scaletech.xyz"

CONF_LINK = "link"
CONF_QR = "qr"
CONF_API_BASE = "api_base"
CONF_TENANT_SLUG = "tenant_slug"
CONF_EMAIL = "email"
CONF_PASSWORD = "password"
CONF_DRIVER_ID = "driver_id"
CONF_LOCATION_ID = "location_id"
CONF_LOCATION_NAME = "location_name"
CONF_LOCATION_LAT = "location_latitude"
CONF_LOCATION_LON = "location_longitude"
CONF_STATION_ID = "station_id"
CONF_STATION_NAME = "station_name"
CONF_STATION_SERIAL = "station_serial"
CONF_CONNECTOR_ID = "connector_id"

CONF_TARGET_KWH = "target_kwh"
CONF_CABLE_SENSOR = "cable_sensor"
CONF_VEHICLE_TRACKER = "vehicle_tracker"
CONF_CHARGE_ZONE = "charge_zone"
CONF_NOTIFY_SERVICE = "notify_service"
CONF_PAY_TIMEOUT = "pay_timeout"
CONF_RADIUS = "radius"
CONF_WINDOW_START = "window_start"
CONF_WINDOW_END = "window_end"
CONF_WAKE_BUTTON = "wake_button"

DEFAULT_PAY_TIMEOUT = 10  # minutes
DEFAULT_RADIUS = 150  # metres around the location's coordinates
POLL_SECONDS = 10  # while waiting for payment authorization
NO_PAYMENT_WAIT = 120  # seconds to wait for confirmation when no payment is needed
PAID_STATUSES = ("authorized", "captured")
UNPAID_STATUS = "pending"
# Session statuses that mean the session is over. The live endpoint can keep
# returning the last session after it ends; such a session is not in progress.
# Compared in lower case with "-", "_" and spaces removed.
FINISHED_SESSION_STATUSES = frozenset(
    {"completed", "complete", "finished", "ended", "stopped", "cancelled", "canceled", "failed", "expired", "closed"}
)
# OCPP connector statuses (compared in lower case).
CONNECTOR_FREE = "available"  # nothing plugged in
CONNECTOR_WAITING = "preparing"  # a car is plugged in and no session is running

# States of the "Start status" sensor: why the last attempt did or did not start.
STATUS_IDLE = "idle"
STATUS_AUTO_OFF = "auto_start_off"
STATUS_AWAY = "away"
STATUS_SCHEDULED = "scheduled"
STATUS_LOCATING = "locating"
STATUS_ALREADY_CHARGING = "already_charging"
STATUS_STARTING = "starting"
STATUS_AWAITING_PAYMENT = "awaiting_payment"
STATUS_STARTED = "started"
STATUS_PAYMENT_TIMEOUT = "payment_timeout"
STATUS_NOT_CONFIRMED = "not_confirmed"
STATUS_FAILED = "failed"
STATUSES = [
    STATUS_IDLE, STATUS_AUTO_OFF, STATUS_AWAY, STATUS_LOCATING, STATUS_SCHEDULED, STATUS_ALREADY_CHARGING, STATUS_STARTING,
    STATUS_AWAITING_PAYMENT, STATUS_STARTED, STATUS_PAYMENT_TIMEOUT, STATUS_NOT_CONFIRMED, STATUS_FAILED,
]

NOTIFICATION_TAG = "scaleev_pay"

# Outcomes worth a warning in the Home Assistant log, and how they read there.
LOGGED_STATUSES = (
    STATUS_AUTO_OFF, STATUS_AWAY, STATUS_ALREADY_CHARGING, STATUS_PAYMENT_TIMEOUT, STATUS_NOT_CONFIRMED, STATUS_FAILED,
)
STATUS_LOG_TEXT = {
    STATUS_IDLE: "waiting for plug-in",
    STATUS_AUTO_OFF: "plug-in skipped, auto-start is off",
    STATUS_AWAY: "plug-in skipped, vehicle not at the charger",
    STATUS_SCHEDULED: "plug-in seen, waiting for charging hours",
    STATUS_LOCATING: "plug-in seen, waiting for an up-to-date vehicle location",
    STATUS_ALREADY_CHARGING: "start skipped, a session is already active",
    STATUS_STARTING: "starting a session",
    STATUS_AWAITING_PAYMENT: "waiting for payment",
    STATUS_STARTED: "charging started",
    STATUS_PAYMENT_TIMEOUT: "charging did not start, payment was not completed",
    STATUS_NOT_CONFIRMED: "charging did not start, the session could not be confirmed",
    STATUS_FAILED: "could not start charging",
}

# How long to wait for the vehicle's tracker to report after a plug-in before
# judging its position with whatever it last reported.
LOCATION_WAIT_MINUTES = 20
