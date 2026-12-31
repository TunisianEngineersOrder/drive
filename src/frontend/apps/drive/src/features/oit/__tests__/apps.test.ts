import { listApps } from "../apps";

const drive = "https://drive.example.org";
const meet = "https://meet.example.org";

describe("listApps", () => {
  it("offers nothing without the setting", () => {
    expect(listApps(undefined)).toEqual([]);
    expect(listApps({})).toEqual([]);
  });

  it("offers nothing when this application is the only one", () => {
    expect(listApps({ drive })).toEqual([]);
  });

  it("keeps the order of the setting", () => {
    expect(listApps({ meet, drive })).toEqual([
      { id: "meet", url: meet },
      { id: "drive", url: drive },
    ]);
  });

  it("leaves out what is not a web address", () => {
    expect(listApps({ meet, other: "javascript:alert(1)" })).toEqual([
      { id: "meet", url: meet },
    ]);
  });
});
