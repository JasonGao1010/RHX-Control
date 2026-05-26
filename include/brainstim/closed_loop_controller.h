#pragma once

#include "brainstim/spatial_hotspot.h"

#include <string>
#include <vector>

namespace brainstim {

enum class ClosedLoopState {
    Monitoring,
    StimOn,
    StimOff
};

struct ClosedLoopConfig {
    double quietStableSeconds = 600.0;
    double stimOnSeconds = 900.0;
    double stimOffSeconds = 600.0;
};

struct StimTarget {
    std::string electrodeId;
    std::string protocolLabel;
};

struct ClosedLoopDecision {
    ClosedLoopState state = ClosedLoopState::Monitoring;
    bool regionChanged = false;
    bool quiet = false;
    bool safetyStop = false;
    std::vector<StimTarget> startTargets;
    std::vector<std::string> stopTargets;
};

class ClosedLoopController {
public:
    explicit ClosedLoopController(
        SpatialHotspotAnalyzer analyzer,
        ClosedLoopConfig config = ClosedLoopConfig{});

    ClosedLoopDecision update(
        double timeSeconds,
        const HotspotRegion& detectedRegion,
        const std::vector<BandPowerSample>& samples);

    ClosedLoopState state() const { return state_; }
    const HotspotRegion& trackedRegion() const { return trackedRegion_; }

private:
    void trackRegion(const HotspotRegion& region, double timeSeconds, ClosedLoopDecision& decision);
    void enterStimOn(double timeSeconds, ClosedLoopDecision& decision);
    void enterStimOff(double timeSeconds, ClosedLoopDecision& decision);
    void stopAll(ClosedLoopDecision& decision);

    SpatialHotspotAnalyzer analyzer_;
    ClosedLoopConfig config_;
    ClosedLoopState state_ = ClosedLoopState::Monitoring;
    HotspotRegion trackedRegion_;
    std::vector<StimTarget> activeTargets_;
    double quietSinceSeconds_ = -1.0;
    double stateSinceSeconds_ = 0.0;
};

const char* toString(ClosedLoopState state);

}  // namespace brainstim
