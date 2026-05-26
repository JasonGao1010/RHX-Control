#include "brainstim/closed_loop_controller.h"
#include "brainstim/electrode_grid.h"
#include "brainstim/mock_backend.h"
#include "brainstim/protocol_compiler.h"
#include "brainstim/protocol_validator.h"
#include "brainstim/rhx_tcp_commands.h"
#include "brainstim/spatial_hotspot.h"
#include "brainstim/stream_processor.h"
#include "brainstim/threshold_controller.h"

#include <cmath>
#include <iomanip>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using namespace brainstim;

namespace {

constexpr double Pi = 3.14159265358979323846;

StimProtocol baseProtocol()
{
    StimProtocol protocol;
    protocol.enabled = true;
    protocol.firstPhaseAmplitudeUa = 20.0;
    protocol.secondPhaseAmplitudeUa = 20.0;
    protocol.firstPhaseDurationUs = 200.0;
    protocol.secondPhaseDurationUs = 200.0;
    protocol.refractoryPeriodUs = 1000.0;
    protocol.postStimAmpSettleUs = 1000.0;
    protocol.threshold.enabled = true;
    protocol.threshold.hysteresisMicrovolts = 10.0;
    return protocol;
}

struct DemoProtocol {
    std::string targetElectrodeId;
    StimProtocol protocol;
};

struct TimelineFrame {
    double timeSeconds = 0.0;
    std::vector<ThresholdSample> samples;
};

std::vector<DemoProtocol> demoProtocols()
{
    auto e00 = baseProtocol();
    e00.threshold.sourceElectrodeId = "E00";
    e00.threshold.thresholdMicrovolts = 80.0;

    auto e05 = baseProtocol();
    e05.firstPhaseAmplitudeUa = 15.0;
    e05.secondPhaseAmplitudeUa = 15.0;
    e05.threshold.sourceElectrodeId = "E00";
    e05.threshold.thresholdMicrovolts = 80.0;

    auto e16 = baseProtocol();
    e16.firstPhaseAmplitudeUa = 30.0;
    e16.secondPhaseAmplitudeUa = 30.0;
    e16.pulseMode = PulseMode::PulseTrain;
    e16.numberOfPulses = 3;
    e16.pulseTrainPeriodUs = 20000.0;
    e16.threshold.sourceElectrodeId = "E16";
    e16.threshold.thresholdMicrovolts = 120.0;
    e16.threshold.hysteresisMicrovolts = 20.0;

    auto e31 = baseProtocol();
    e31.polarity = StimPolarity::PositiveFirst;
    e31.firstPhaseAmplitudeUa = 12.0;
    e31.secondPhaseAmplitudeUa = 12.0;
    e31.threshold.sourceElectrodeId = "E31";
    e31.threshold.thresholdMicrovolts = -60.0;
    e31.threshold.hysteresisMicrovolts = 8.0;
    e31.threshold.direction = ThresholdDirection::Below;

    return {
        DemoProtocol{"E00", e00},
        DemoProtocol{"E05", e05},
        DemoProtocol{"E16", e16},
        DemoProtocol{"E31", e31},
    };
}

std::vector<TimelineFrame> demoTimeline()
{
    return {
        TimelineFrame{0.0, {ThresholdSample{"E00", 55.0}, ThresholdSample{"E16", 70.0}, ThresholdSample{"E31", -20.0}}},
        TimelineFrame{1.0, {ThresholdSample{"E00", 88.0}, ThresholdSample{"E16", 90.0}, ThresholdSample{"E31", -30.0}}},
        TimelineFrame{2.0, {ThresholdSample{"E00", 74.0}, ThresholdSample{"E16", 135.0}, ThresholdSample{"E31", -70.0}}},
        TimelineFrame{3.0, {ThresholdSample{"E00", 64.0}, ThresholdSample{"E16", 118.0}, ThresholdSample{"E31", -55.0}}},
        TimelineFrame{4.0, {ThresholdSample{"E00", 50.0}, ThresholdSample{"E16", 95.0}, ThresholdSample{"E31", -40.0}}},
    };
}

std::vector<std::vector<double>> requirementRawBlock(
    const ElectrodeGrid& grid,
    double sampleRateHz,
    double seconds,
    double defaultThirtyHzAmplitude,
    const std::vector<std::pair<std::string, double>>& overrides)
{
    const int count = static_cast<int>(std::llround(sampleRateHz * seconds));
    std::vector<double> amplitudes(ElectrodeGrid::Count, defaultThirtyHzAmplitude);
    for (const auto& item : overrides) {
        const auto& electrode = grid.byId(item.first);
        amplitudes[electrode.row * ElectrodeGrid::Cols + electrode.col] = item.second;
    }

    std::vector<std::vector<double>> channels(ElectrodeGrid::Count, std::vector<double>(count, 0.0));
    for (int channel = 0; channel < ElectrodeGrid::Count; ++channel) {
        for (int i = 0; i < count; ++i) {
            const double t = static_cast<double>(i) / sampleRateHz;
            channels[channel][i] =
                amplitudes[channel] * std::sin(2.0 * Pi * 30.0 * t)
                + 0.04 * std::sin(2.0 * Pi * 10.0 * t)
                + 0.02 * std::sin(2.0 * Pi * 50.0 * t);
        }
    }
    return channels;
}

std::string joinIds(const std::vector<std::string>& ids)
{
    std::ostringstream out;
    for (std::size_t i = 0; i < ids.size(); ++i) {
        if (i > 0) out << ',';
        out << ids[i];
    }
    return out.str();
}

void printClosedLoopDecision(double timeSeconds, const ClosedLoopDecision& decision)
{
    std::cout << "  t=" << std::fixed << std::setprecision(0) << timeSeconds
              << "s state=" << toString(decision.state)
              << " quiet=" << (decision.quiet ? "yes" : "no")
              << " safety_stop=" << (decision.safetyStop ? "yes" : "no");
    if (!decision.startTargets.empty()) {
        std::cout << " start=";
        for (std::size_t i = 0; i < decision.startTargets.size(); ++i) {
            if (i > 0) std::cout << ',';
            std::cout << decision.startTargets[i].electrodeId
                      << '(' << decision.startTargets[i].protocolLabel << ')';
        }
    }
    if (!decision.stopTargets.empty()) {
        std::cout << " stop=" << joinIds(decision.stopTargets);
    }
    std::cout << '\n';
}

std::string thresholdText(const StimProtocol& protocol)
{
    const char* direction = protocol.threshold.direction == ThresholdDirection::Above ? ">=" : "<=";
    return std::string(direction) + " " + std::to_string(static_cast<int>(protocol.threshold.thresholdMicrovolts)) +
        " uV, hysteresis " + std::to_string(static_cast<int>(protocol.threshold.hysteresisMicrovolts)) + " uV";
}

void printGrid(const ElectrodeGrid& grid)
{
    std::cout << "Grid mapping, logical electrode to RHS stream:channel\n";
    for (int row = 0; row < ElectrodeGrid::Rows; ++row) {
        std::cout << "row " << row << ": ";
        for (int col = 0; col < ElectrodeGrid::Cols; ++col) {
            const auto& electrode = grid.at(row, col);
            std::cout << electrode.id << "(" << electrode.stream << ':' << electrode.channel << ")";
            if (col + 1 < ElectrodeGrid::Cols) std::cout << ' ';
        }
        std::cout << '\n';
    }
}

void printActiveGrid(const ElectrodeGrid& grid, const ThresholdController& controller)
{
    for (int row = 0; row < ElectrodeGrid::Rows; ++row) {
        std::cout << "  ";
        for (int col = 0; col < ElectrodeGrid::Cols; ++col) {
            const auto& electrode = grid.at(row, col);
            bool isActive = false;
            try {
                isActive = controller.active(electrode.id);
            } catch (const std::out_of_range&) {
                isActive = false;
            }
            std::cout << (isActive ? "[XX]" : "[..]");
        }
        std::cout << '\n';
    }
}

void printPlans(const std::vector<CompiledStimPlan>& plans, const RhxTcpCommandBuilder& builder)
{
    std::cout << "\nCompiled stimulation plans\n";
    for (const auto& plan : plans) {
        std::cout << "  " << plan.electrode.id
                  << " source=" << plan.protocol.threshold.sourceElectrodeId
                  << " rhs=" << plan.electrode.stream << ':' << plan.electrode.channel
                  << " rhx=" << builder.channelName(plan.electrode)
                  << " shape=" << toString(plan.protocol.shape)
                  << " mode=" << toString(plan.protocol.pulseMode)
                  << " threshold " << thresholdText(plan.protocol)
                  << " start=" << plan.eventStartStim
                  << " phase2=" << plan.eventStimPhase2
                  << " end=" << plan.eventEndStim
                  << " pos_steps=" << plan.positiveMagnitudeSteps
                  << " neg_steps=" << plan.negativeMagnitudeSteps << '\n';
    }
}

void printCommandPreview(const std::vector<std::string>& commands)
{
    constexpr std::size_t PreviewLimit = 28;
    std::cout << "\nRHX TCP dry-run command preview, " << commands.size() << " commands generated\n";
    for (std::size_t index = 0; index < commands.size() && index < PreviewLimit; ++index) {
        std::cout << "  " << commands[index] << '\n';
    }
    if (commands.size() > PreviewLimit) {
        std::cout << "  ... " << commands.size() - PreviewLimit << " more commands omitted from preview\n";
    }
}

void printBackendEvents(const std::vector<std::string>& events)
{
    std::cout << "\nMock backend event log\n";
    for (const auto& event : events) {
        std::cout << "  " << event << '\n';
    }
}

void printRequirementV1Scenario()
{
    const auto grid = ElectrodeGrid::defaultRhs32();
    StreamProcessorConfig streamConfig;
    streamConfig.windowSeconds = 1.0;
    streamConfig.stepSeconds = 1.0;

    RequirementV1StreamProcessor streamProcessor(grid, streamConfig);
    const auto baselineRaw = requirementRawBlock(grid, streamConfig.inputSampleRateHz, 1.0, 0.20, {});
    const auto baselines = streamProcessor.calibrateBaselines(baselineRaw);

    const auto eventRaw = requirementRawBlock(
        grid,
        streamConfig.inputSampleRateHz,
        1.0,
        0.20,
        {{"E10", 1.0}, {"E11", 1.0}, {"E18", 1.0}});
    const auto eventWindows = streamProcessor.computeWindows(eventRaw, baselines);
    const auto quietWindows = streamProcessor.computeWindows(baselineRaw, baselines);

    SpatialHotspotAnalyzer analyzer(grid);
    const auto region = analyzer.analyze(eventWindows.front().samples);

    std::cout << "\nRequirement V1 PSD/Core/Sub-core scenario\n";
    std::cout << "  preprocessing: 30000 Hz input -> 2000 Hz, 0.1-200 Hz band-pass, 50/150/200 Hz notch\n";
    std::cout << "  PSD band: 20-40 Hz, window=" << streamConfig.windowSeconds
              << "s, step=" << streamConfig.stepSeconds << "s\n";
    if (!region.detected) {
        std::cout << "  no Core region detected\n";
        return;
    }
    std::cout << "  detected Core at row=" << region.row << " col=" << region.col
              << " core=" << joinIds(region.coreIds)
              << " hot=" << joinIds(region.hotCoreIds)
              << " subcore=" << joinIds(region.subcoreIds) << '\n';

    ClosedLoopController controller(analyzer, ClosedLoopConfig{600.0, 900.0, 600.0});
    printClosedLoopDecision(0.0, controller.update(0.0, region, eventWindows.front().samples));
    printClosedLoopDecision(100.0, controller.update(100.0, HotspotRegion{}, quietWindows.front().samples));
    printClosedLoopDecision(700.0, controller.update(700.0, HotspotRegion{}, quietWindows.front().samples));
    printClosedLoopDecision(1600.0, controller.update(1600.0, HotspotRegion{}, quietWindows.front().samples));
    printClosedLoopDecision(2200.0, controller.update(2200.0, HotspotRegion{}, quietWindows.front().samples));
    printClosedLoopDecision(2300.0, controller.update(2300.0, HotspotRegion{}, eventWindows.front().samples));
}

}  // namespace

int main()
{
    const auto grid = ElectrodeGrid::defaultRhs32();
    const auto protocols = demoProtocols();

    ProtocolValidator validator(SafetyLimits{}, ValidationMode::Simulation);
    ProtocolCompiler compiler(CompilerConfig{30000.0, 0.1});
    RhxTcpCommandBuilder tcpBuilder;

    std::vector<CompiledStimPlan> plans;
    for (const auto& item : protocols) {
        const auto& electrode = grid.byId(item.targetElectrodeId);
        const auto validation = validator.validate(electrode, item.protocol);
        if (!validation.ok()) {
            for (const auto& error : validation.errors) {
                std::cerr << "error: " << item.targetElectrodeId << ": " << error << '\n';
            }
            return 1;
        }
        plans.push_back(compiler.compile(electrode, item.protocol));
    }

    MockBackend backend;
    backend.upload(plans);
    ThresholdController controller(plans);

    std::cout << "BrainStim functional simulation\n";
    std::cout << "Sample rate: 30000 Hz, stimulation step: 0.1 uA\n\n";

    printGrid(grid);
    printPlans(plans, tcpBuilder);

    std::cout << "\nThreshold timeline simulation\n";
    for (const auto& frame : demoTimeline()) {
        const auto decisions = controller.update(frame.samples, backend);

        std::cout << "t=" << std::fixed << std::setprecision(1) << frame.timeSeconds << "s samples:";
        for (const auto& sample : frame.samples) {
            std::cout << ' ' << sample.electrodeId << '=' << sample.valueMicrovolts << "uV";
        }
        std::cout << '\n';

        std::cout << "  decisions:";
        if (decisions.empty()) {
            std::cout << " none";
        } else {
            for (const auto& decision : decisions) {
                std::cout << ' ' << decision.electrodeId << '=' << (decision.active ? "active" : "idle");
            }
        }
        std::cout << '\n';
        printActiveGrid(grid, controller);
    }

    printCommandPreview(tcpBuilder.uploadCommands(plans));
    printBackendEvents(backend.events());
    printRequirementV1Scenario();
    return 0;
}
