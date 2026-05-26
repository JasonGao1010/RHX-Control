#include "brainstim/rhx_tcp_commands.h"

#include <cmath>
#include <iomanip>
#include <sstream>
#include <stdexcept>
#include <utility>

namespace brainstim {

namespace {

std::string normalizedManualKey(const std::string& key)
{
    if (key.size() != 2) {
        throw std::invalid_argument("manual trigger key must be F1..F8");
    }
    const char first = key[0] == 'f' ? 'F' : key[0];
    const char second = key[1];
    if (first != 'F' || second < '1' || second > '8') {
        throw std::invalid_argument("manual trigger key must be F1..F8");
    }
    return std::string{first, second};
}

std::string indexedTriggerSource(const std::string& prefix, int sourceIndex, int sourceCount)
{
    if (sourceIndex < 0 || sourceIndex >= sourceCount) {
        throw std::invalid_argument("trigger source index outside supported range");
    }

    std::ostringstream out;
    out << prefix << std::setw(2) << std::setfill('0') << sourceIndex + 1;
    return out.str();
}

}  // namespace

RhxTcpCommandConfig RhxTcpCommandConfig::rhs2116PortPairs()
{
    RhxTcpCommandConfig config;
    config.streamPortNames = {"A", "A", "B", "B", "C", "C", "D", "D"};
    config.streamChannelOffsets = {0, 16, 0, 16, 0, 16, 0, 16};
    return config;
}

RhxTcpCommandConfig RhxTcpCommandConfig::onePortPerStream()
{
    RhxTcpCommandConfig config;
    config.streamPortNames = {"A", "B", "C", "D", "E", "F", "G", "H"};
    config.streamChannelOffsets = {0, 0, 0, 0, 0, 0, 0, 0};
    return config;
}

RhxTcpCommandBuilder::RhxTcpCommandBuilder(RhxTcpCommandConfig config) : config_(std::move(config))
{
    if (config_.streamPortNames.size() != config_.streamChannelOffsets.size()) {
        throw std::invalid_argument("streamPortNames and streamChannelOffsets must have the same size");
    }
    if (config_.streamPortNames.empty()) {
        throw std::invalid_argument("at least one stream mapping is required");
    }
    for (int offset : config_.streamChannelOffsets) {
        if (offset < 0) {
            throw std::invalid_argument("stream channel offsets must be non-negative");
        }
    }
    config_.manualTriggerKey = normalizedManualKey(config_.manualTriggerKey);
}

std::string RhxTcpCommandBuilder::channelName(const ElectrodeAddress& electrode) const
{
    if (electrode.stream < 0 || electrode.stream >= static_cast<int>(config_.streamPortNames.size())) {
        throw std::out_of_range("electrode stream outside RHX TCP mapping");
    }
    if (electrode.channel < 0) {
        throw std::out_of_range("electrode channel must be non-negative");
    }

    const int nativeChannel = config_.streamChannelOffsets[electrode.stream] + electrode.channel;
    if (nativeChannel > 999) {
        throw std::out_of_range("RHX native channel number exceeds three-digit command format");
    }

    std::ostringstream out;
    out << config_.streamPortNames[electrode.stream] << '-'
        << std::setw(3) << std::setfill('0') << nativeChannel;
    return out.str();
}

std::vector<std::string> RhxTcpCommandBuilder::uploadCommands(const CompiledStimPlan& plan) const
{
    const std::string channel = channelName(plan.electrode);
    const std::string manualKey = resolvedManualTriggerKey("");
    const StimProtocol& protocol = plan.protocol;

    std::vector<std::string> commands;
    commands.push_back(setCommand(channel, "StimEnabled", "false"));
    commands.push_back(setCommand(channel, "Shape", toString(protocol.shape)));
    commands.push_back(setCommand(channel, "Polarity", toString(protocol.polarity)));
    commands.push_back(setCommand(channel, "Source", triggerSourceValue(protocol, manualKey)));
    commands.push_back(setCommand(channel, "TriggerEdgeOrLevel", triggerEdgeOrLevelValue(protocol)));
    commands.push_back(setCommand(channel, "TriggerHighOrLow", triggerHighOrLowValue(protocol)));
    commands.push_back(setCommand(channel, "PulseOrTrain", toString(protocol.pulseMode)));
    commands.push_back(setCommand(channel, "NumberOfStimPulses", std::to_string(protocol.numberOfPulses)));
    commands.push_back(setCommand(channel, "FirstPhaseDurationMicroseconds", formatDouble(protocol.firstPhaseDurationUs)));
    commands.push_back(setCommand(channel, "SecondPhaseDurationMicroseconds", formatDouble(protocol.secondPhaseDurationUs)));
    commands.push_back(setCommand(channel, "InterphaseDelayMicroseconds", formatDouble(protocol.interphaseDelayUs)));
    commands.push_back(setCommand(channel, "FirstPhaseAmplitudeMicroAmps", formatDouble(protocol.firstPhaseAmplitudeUa)));
    commands.push_back(setCommand(channel, "SecondPhaseAmplitudeMicroAmps", formatDouble(protocol.secondPhaseAmplitudeUa)));
    commands.push_back(setCommand(channel, "PostTriggerDelayMicroseconds", formatDouble(protocol.postTriggerDelayUs)));
    commands.push_back(setCommand(channel, "PulseTrainPeriodMicroseconds", formatDouble(protocol.pulseTrainPeriodUs)));
    commands.push_back(setCommand(channel, "RefractoryPeriodMicroseconds", formatDouble(protocol.refractoryPeriodUs)));
    commands.push_back(setCommand(channel, "MaintainAmpSettle", boolString(protocol.maintainAmpSettle)));
    commands.push_back(setCommand(channel, "EnableAmpSettle", boolString(protocol.enableAmpSettle)));
    commands.push_back(setCommand(channel, "PreStimAmpSettleMicroseconds", formatDouble(protocol.preStimAmpSettleUs)));
    commands.push_back(setCommand(channel, "PostStimAmpSettleMicroseconds", formatDouble(protocol.postStimAmpSettleUs)));
    commands.push_back(setCommand(channel, "EnableChargeRecovery", boolString(protocol.enableChargeRecovery)));
    commands.push_back(setCommand(channel, "PostStimChargeRecovOnMicroseconds", formatDouble(protocol.postStimChargeRecoveryOnUs)));
    commands.push_back(setCommand(channel, "PostStimChargeRecovOffMicroseconds", formatDouble(protocol.postStimChargeRecoveryOffUs)));
    commands.push_back(setCommand(channel, "StimEnabled", boolString(protocol.enabled)));
    commands.push_back(executeCommand("uploadstimparameters", channel));
    return commands;
}

std::vector<std::string> RhxTcpCommandBuilder::uploadCommands(const std::vector<CompiledStimPlan>& plans) const
{
    std::vector<std::string> commands;
    for (const auto& plan : plans) {
        const auto planCommands = uploadCommands(plan);
        commands.insert(commands.end(), planCommands.begin(), planCommands.end());
    }
    return commands;
}

std::string RhxTcpCommandBuilder::triggerOnCommand(const std::string& manualTriggerKey) const
{
    return executeCommand("manualstimtriggeron", resolvedManualTriggerKey(manualTriggerKey));
}

std::string RhxTcpCommandBuilder::triggerOffCommand(const std::string& manualTriggerKey) const
{
    return executeCommand("manualstimtriggeroff", resolvedManualTriggerKey(manualTriggerKey));
}

std::string RhxTcpCommandBuilder::triggerPulseCommand(const std::string& manualTriggerKey) const
{
    return executeCommand("manualstimtriggerpulse", resolvedManualTriggerKey(manualTriggerKey));
}

std::vector<std::string> RhxTcpCommandBuilder::allManualTriggerOffCommands() const
{
    std::vector<std::string> commands;
    for (int key = 1; key <= 8; ++key) {
        commands.push_back(triggerOffCommand("F" + std::to_string(key)));
    }
    return commands;
}

std::string RhxTcpCommandBuilder::join(const std::vector<std::string>& commands)
{
    std::string joined;
    for (const auto& command : commands) {
        joined += command;
        if (!joined.empty() && joined.back() != ';') {
            joined += ';';
        }
        joined += '\n';
    }
    return joined;
}

std::string RhxTcpCommandBuilder::resolvedManualTriggerKey(const std::string& manualTriggerKey) const
{
    if (manualTriggerKey.empty()) {
        return config_.manualTriggerKey;
    }
    return normalizedManualKey(manualTriggerKey);
}

std::string RhxTcpCommandBuilder::setCommand(
    const std::string& channelName,
    const std::string& parameter,
    const std::string& value) const
{
    return "set " + channelName + "." + parameter + " " + value + ";";
}

std::string RhxTcpCommandBuilder::executeCommand(const std::string& action, const std::string& parameter) const
{
    return "execute " + action + " " + parameter + ";";
}

std::string RhxTcpCommandBuilder::formatDouble(double value) const
{
    if (std::fabs(value - std::llround(value)) < 1.0e-9) {
        return std::to_string(static_cast<long long>(std::llround(value)));
    }

    std::ostringstream out;
    out << std::fixed << std::setprecision(6) << value;
    std::string text = out.str();
    while (!text.empty() && text.back() == '0') {
        text.pop_back();
    }
    if (!text.empty() && text.back() == '.') {
        text.pop_back();
    }
    return text;
}

std::string RhxTcpCommandBuilder::boolString(bool value) const
{
    return value ? "true" : "false";
}

std::string RhxTcpCommandBuilder::triggerSourceValue(
    const StimProtocol& protocol,
    const std::string& manualTriggerKey) const
{
    switch (protocol.trigger.sourceType) {
    case TriggerSourceType::DigitalIn:
        return indexedTriggerSource("DigitalIn", protocol.trigger.sourceIndex, 16);
    case TriggerSourceType::AnalogIn:
        return indexedTriggerSource("AnalogIn", protocol.trigger.sourceIndex, 8);
    case TriggerSourceType::Manual:
    case TriggerSourceType::Threshold:
        return "KeyPress" + manualTriggerKey;
    }
    return "KeyPress" + manualTriggerKey;
}

std::string RhxTcpCommandBuilder::triggerEdgeOrLevelValue(const StimProtocol& protocol) const
{
    return protocol.trigger.edgeTriggered ? "Edge" : "Level";
}

std::string RhxTcpCommandBuilder::triggerHighOrLowValue(const StimProtocol& protocol) const
{
    return protocol.trigger.triggerOnLow ? "Low" : "High";
}

}  // namespace brainstim
