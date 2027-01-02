// A module header that no include/ entry links to.
#pragma once

namespace fx {

/** A gadget with an id. */
class Gadget {
 public:
  /** The id of the gadget. */
  [[nodiscard]] int id() const { return 2; }
};

/** Returns the tool id. */
int tool_id();

}  // namespace fx
