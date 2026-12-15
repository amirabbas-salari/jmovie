import { useContext } from "react";
import { MyListsContext } from "../context/contexts";

export function useMyLists() {
  const ctx = useContext(MyListsContext);
  if (!ctx) throw new Error("useMyLists must be used within MyListsProvider");
  return ctx;
}
