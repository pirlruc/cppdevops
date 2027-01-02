// A module header that no include/ entry links to. Gadget has no
// documentation on any of its declarations.
#pragma once

namespace fx {

class Gadget {
 public:
  /** The id of the gadget. */
  [[nodiscard]] int id() const { return 2; }
};

/** Returns the tool id. */
int tool_id();

}  // namespace fx
