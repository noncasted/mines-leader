using System;
using System.IO;
using System.Reflection;
using UnityEditor;
using UnityEngine;

namespace Internal;

/// <summary>
///     Applies the Unity 7 WebGL size linker switches (UseSystemResourceKeys and BCL vector
///     substitutions) through Unity's VMUnityLinkerAdditionalArgs diagnostic switch around every WebGL player build.
///     InvariantGlobalization is enabled by default for WebGL in Unity 7000.0.0b2+.
/// </summary>
public sealed class WebGlSizeBuildStep : IPlayerBuildStep
{
    private const string _switchName = "VMUnityLinkerAdditionalArgs";
    private const string _substitutionsRelativePath = "../../tools/framework/client/measurements/stripping/vector-substitutions.xml";
    private static readonly ILog _log = Logs.Of(typeof(WebGlSizeBuildStep));

    private object _previousValue;
    private bool _applied;

    public void BeforeBuild(BuildTarget target)
    {
        if (target != BuildTarget.WebGL)
            return;

        var substitutionsPath = Path.GetFullPath(Path.Combine(Application.dataPath, _substitutionsRelativePath));

        if (File.Exists(substitutionsPath) == false)
            throw new FileNotFoundException($"Missing UnityLinker vector substitutions file: {substitutionsPath}", substitutionsPath);

        var arguments = $"--dotnet-runtime-feature=UseSystemResourceKeys --substitutions={substitutionsPath}";
        var diagnosticSwitch = GetDiagnosticSwitch();
        var valueProperty = diagnosticSwitch.GetType().GetProperty("value")
                            ?? throw new MissingMemberException(diagnosticSwitch.GetType().FullName, "value");

        _previousValue = valueProperty.GetValue(diagnosticSwitch);
        valueProperty.SetValue(diagnosticSwitch, arguments);
        _applied = true;

        _log.Info("WebGL UnityLinker arguments: {Arguments}", arguments);
    }

    public void AfterBuild(BuildTarget target, bool succeeded)
    {
        if (_applied == false)
            return;

        _applied = false;

        var diagnosticSwitch = GetDiagnosticSwitch();
        var valueProperty = diagnosticSwitch.GetType().GetProperty("value")
                            ?? throw new MissingMemberException(diagnosticSwitch.GetType().FullName, "value");

        valueProperty.SetValue(diagnosticSwitch, _previousValue);
        _previousValue = null;
    }

    private static object GetDiagnosticSwitch()
    {
        var get = typeof(Debug).GetMethod("GetDiagnosticSwitch", BindingFlags.NonPublic | BindingFlags.Static)
                  ?? throw new MissingMethodException("UnityEngine.Debug.GetDiagnosticSwitch");

        return get.Invoke(null, new object[] { _switchName })
               ?? throw new InvalidOperationException($"No diagnostic switch {_switchName} in this editor");
    }
}
