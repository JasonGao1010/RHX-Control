#pragma once

#include "brainstim/protocol_compiler.h"

#include <string>
#include <vector>

namespace brainstim {

struct RhxTcpCommandConfig {
    std::string manualTriggerKey = "F1";
    std::vector<std::string> streamPortNames = {"A", "A", "B", "B", "C", "C", "D", "D"};
    std::vector<int> streamChannelOffsets = {0, 16, 0, 16, 0, 16, 0, 16};

    static RhxTcpCommandConfig rhs2116PortPairs();
    static RhxTcpCommandConfig onePortPerStream();
};

class RhxTcpCommandBuilder {
public:
    explicit RhxTcpCommandBuilder(RhxTcpCommandConfig config = RhxTcpCommandConfig::rhs2116PortPairs());

    std::string channelName(const ElectrodeAddress& electrode) const;
    std::vector<std::string> uploadCommands(const CompiledStimPlan& plan) const;
    std::vector<std::string> uploadCommands(const std::vector<CompiledStimPlan>& plans) const;

    std::string triggerOnCommand(const std::string& manualTriggerKey = "") const;
    std::string triggerOffCommand(const std::string& manualTriggerKey = "") const;
    std::string triggerPulseCommand(const std::string& manualTriggerKey = "") const;
    std::vector<std::string> allManualTriggerOffCommands() const;

    static std::string join(const std::vector<std::string>& commands);

private:
    std::string resolvedManualTriggerKey(const std::string& manualTriggerKey) const;
    std::string setCommand(const std::string& channelName, const std::string& parameter, const std::string& value) const;
    std::string executeCommand(const std::string& action, const std::string& parameter) const;
    std::string formatDouble(double value) const;
    std::string boolString(bool value) const;
    std::string triggerSourceValue(const StimProtocol& protocol, const std::string& manualTriggerKey) const;
    std::string triggerEdgeOrLevelValue(const StimProtocol& protocol) const;
    std::string triggerHighOrLowValue(const StimProtocol& protocol) const;

    RhxTcpCommandConfig config_;
};

}  // namespace brainstim
