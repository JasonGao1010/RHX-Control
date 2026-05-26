#pragma once

#include "brainstim/electrode_grid.h"
#include "brainstim/protocol.h"

#include <map>
#include <string>

namespace brainstim {

struct CompilerConfig {
    double sampleRateHz = 30000.0;
    double stimStepSizeUa = 0.1;
};

struct CompiledStimPlan {
    ElectrodeAddress electrode;
    StimProtocol protocol;
    int eventAmpSettleOn = 65535;
    int eventStartStim = 65535;
    int eventStimPhase2 = 65535;
    int eventStimPhase3 = 65535;
    int eventEndStim = 65535;
    int eventRepeatStim = 65535;
    int eventAmpSettleOff = 0;
    int eventChargeRecoveryOn = 65535;
    int eventChargeRecoveryOff = 0;
    int eventAmpSettleOnRepeat = 65535;
    int eventAmpSettleOffRepeat = 65535;
    int eventEnd = 65534;
    int positiveMagnitudeSteps = 0;
    int negativeMagnitudeSteps = 0;
};

class ProtocolCompiler {
public:
    static constexpr int Never = 65535;

    explicit ProtocolCompiler(CompilerConfig config);

    CompiledStimPlan compile(const ElectrodeAddress& electrode, const StimProtocol& protocol) const;

private:
    int ticks(double microseconds) const;
    int magnitudeSteps(double microamps) const;

    CompilerConfig config_;
};

}  // namespace brainstim
