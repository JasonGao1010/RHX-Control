#pragma once

#include "brainstim/protocol_compiler.h"

#include <string>
#include <vector>

namespace brainstim {

struct BackendCommand {
    std::string electrodeId;
    CompiledStimPlan plan;
};

class MockBackend {
public:
    void upload(const std::vector<CompiledStimPlan>& plans);
    void triggerOn(const std::string& electrodeId);
    void triggerOff(const std::string& electrodeId);
    void stopAll();

    const std::vector<BackendCommand>& uploaded() const { return uploaded_; }
    const std::vector<std::string>& events() const { return events_; }
    bool stopped() const { return stopped_; }

private:
    std::vector<BackendCommand> uploaded_;
    std::vector<std::string> events_;
    bool stopped_ = false;
};

}  // namespace brainstim
