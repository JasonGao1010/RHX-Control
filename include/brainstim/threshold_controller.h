#pragma once

#include "brainstim/mock_backend.h"
#include "brainstim/protocol_compiler.h"

#include <map>
#include <string>
#include <vector>

namespace brainstim {

struct ThresholdSample {
    std::string electrodeId;
    double valueMicrovolts = 0.0;
};

struct ThresholdDecision {
    std::string electrodeId;
    bool active = false;
};

class ThresholdController {
public:
    explicit ThresholdController(std::vector<CompiledStimPlan> plans);

    std::vector<ThresholdDecision> update(const std::vector<ThresholdSample>& samples, MockBackend& backend);
    bool active(const std::string& electrodeId) const;

private:
    bool shouldActivate(const CompiledStimPlan& plan, double value, bool currentlyActive) const;

    std::map<std::string, CompiledStimPlan> plans_;
    std::map<std::string, std::vector<std::string>> targetIdsBySource_;
    std::map<std::string, bool> active_;
};

}  // namespace brainstim
