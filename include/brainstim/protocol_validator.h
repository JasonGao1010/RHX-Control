#pragma once

#include "brainstim/electrode_grid.h"
#include "brainstim/protocol.h"

#include <string>
#include <vector>

namespace brainstim {

enum class ValidationMode {
    Simulation,
    LiveHardware
};

struct SafetyLimits {
    bool approvedForLiveHardware = false;
    double maxAmplitudeUa = 2550.0;
    double maxPhaseDurationUs = 5000.0;
    double maxPulseTrainFrequencyHz = 1000.0;
    double maxChargePerPhaseNanoCoulombs = 2550.0 * 5000.0 / 1000.0;
};

struct ValidationResult {
    std::vector<std::string> errors;
    std::vector<std::string> warnings;

    bool ok() const { return errors.empty(); }
};

class ProtocolValidator {
public:
    ProtocolValidator(SafetyLimits limits, ValidationMode mode);

    ValidationResult validate(const ElectrodeAddress& electrode, const StimProtocol& protocol) const;

private:
    double totalPulseDurationUs(const StimProtocol& protocol) const;
    double phaseChargeNanoCoulombs(double microamps, double microseconds) const;

    SafetyLimits limits_;
    ValidationMode mode_;
};

}  // namespace brainstim
