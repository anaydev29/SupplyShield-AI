export type RiskLevel = "low" | "medium" | "high" | "critical";
export type DataSource = "real_partner" | "real_api" | "iot_device" | "synthetic_demo";
export type TempZone = "ambient" | "cool" | "chilled" | "frozen";
export type CommitmentStatus = "unverified" | "pending" | "confirmed" | "declined";

export interface ShipmentSummary {
  id: string;
  shipmentCode: string;
  productName: string;
  quantityKg: number;
  originName: string;
  destinationName: string;
  status: string;
  riskScore: number;
  riskLevel: RiskLevel;
  currentTempC: number;
  targetRangeC: string;
  etaDeltaLabel: string;
  alertNote: string;
  currentLat: number;
  currentLng: number;
  tempHistoryC: number[];
  dataSource: DataSource;
}

export interface RescueOption {
  id: string;
  rank: number;
  optionType: string;
  title: string;
  summary: string;
  estimatedCostInr: number;
  relativeRisk: RiskLevel;
  recommended?: boolean;
}

export interface WarehouseItem {
  id: string;
  name: string;
  city: string;
  tempZone: TempZone;
  distanceKm: number;
  availableCapacityKg: number;
  totalCapacityKg: number;
  costPerKgDayInr: number;
  verifiedAt: string;
  dataSource: DataSource;
  lat: number;
  lng: number;
}

export interface BuyerAllocation {
  buyerId: string;
  buyerName: string;
  buyerType: string;
  city: string;
  allocatedKg: number;
  distanceKm: number;
  offeredPriceInr: number;
  commitmentStatus: CommitmentStatus;
  dataSource: DataSource;
}

export interface RouteComparison {
  routeId: string;
  label: string;
  distanceKm: number;
  estimatedMinutes: number;
  estimatedFuelCostInr: number;
  timeSavedMinutes: number;
  relativeRisk: RiskLevel;
  recommended?: boolean;
}

export interface AgentTraceStep {
  agentName: string;
  roleLabel: string;
  status: "completed" | "paused" | "pending";
  latencyMs: number;
  detail: string;
}

export interface AuditEntry {
  id: string;
  timestamp: string;
  actor: string;
  action: string;
  entity: string;
  note: string;
}
